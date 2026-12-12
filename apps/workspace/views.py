"""Internal VMD Workspace views & Tenant-Isolated Client Portal views."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from apps.accounts.models import UserRole
from apps.accounts.permissions import role_required, staff_required
from apps.core.models import SystemAuditLog
from apps.crm.models import ClientOrganization, CrmLead, Quotation
from apps.marketing.models import ConsultationEnquiry
from .models import Invoice, Project, ProjectMilestone, SupportTicket


@staff_required
def workspace_home(request):
    """Executive overview for internal VMD staff."""
    open_leads = CrmLead.objects.exclude(pipeline_stage__in=[CrmLead.Stage.WON, CrmLead.Stage.LOST]).count()
    inbound_new = ConsultationEnquiry.objects.filter(crm_lead__isnull=True).count()
    active_projects = Project.objects.filter(status__in=[Project.Status.DISCOVERY, Project.Status.ACTIVE, Project.Status.QA]).count()
    unpaid_invoices = Invoice.objects.filter(status__in=[Invoice.Status.ISSUED, Invoice.Status.OVERDUE]).count()
    open_tickets = SupportTicket.objects.exclude(status=SupportTicket.Status.RESOLVED).count()

    country_counts = {
        iso: CrmLead.objects.filter(country_iso=iso).count()
        for iso in ("AE", "US", "IN")
    }
    recent_audit = SystemAuditLog.objects.select_related("actor")[:10]
    return render(
        request,
        "workspace/dashboard.html",
        {
            "page_title": "Dashboard | VMD Workspace",
            "metrics": {
                "open_leads": open_leads,
                "inbound_new": inbound_new,
                "active_projects": active_projects,
                "unpaid_invoices": unpaid_invoices,
                "open_tickets": open_tickets,
            },
            "country_counts": country_counts,
            "recent_audit": recent_audit,
        },
    )


@staff_required
def projects_view(request):
    projects = Project.objects.select_related("organization", "manager").prefetch_related("milestones").all()
    organizations = ClientOrganization.objects.all()
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        org_id = request.POST.get("organization_id")
        division_slug = request.POST.get("division_slug", "digital")
        if title and org_id:
            org = get_object_or_404(ClientOrganization, pk=org_id)
            with transaction.atomic():
                seq = Project.objects.count() + 1
                proj = Project.objects.create(
                    code=f"VMD-PRJ-{seq:03d}",
                    title=title,
                    organization=org,
                    manager=request.user,
                    division_slug=division_slug,
                )
                SystemAuditLog.objects.create(
                    actor=request.user,
                    action_type="PROJECT_CREATED",
                    target_model="Project",
                    target_id=str(proj.id),
                    summary=f"Created project {proj.code} for {org.name}",
                    ip_address=request.META.get("REMOTE_ADDR"),
                )
            messages.success(request, f"Project {proj.code} created.")
            return redirect("workspace_projects")
    return render(
        request,
        "workspace/projects.html",
        {
            "page_title": "Projects & Milestones | VMD Workspace",
            "projects": projects,
            "organizations": organizations,
        },
    )


@staff_required
@require_POST
def increment_revision(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    with transaction.atomic():
        Project.objects.filter(pk=project.pk).update(revisions_used=F("revisions_used") + 1)
        project.refresh_from_db()
        SystemAuditLog.objects.create(
            actor=request.user,
            action_type="REVISION_LOGGED",
            target_model="Project",
            target_id=str(project.id),
            summary=f"Logged revision {project.revisions_used}/{project.revision_limit} on {project.code}",
            ip_address=request.META.get("REMOTE_ADDR"),
        )
    if project.revisions_used > project.revision_limit:
        messages.warning(request, f"{project.code} exceeded the {project.revision_limit}-revision cap ({project.revisions_used} used).")
    else:
        messages.success(request, f"Revision logged ({project.revisions_used}/{project.revision_limit}).")
    return redirect("workspace_projects")


@role_required(UserRole.FINANCE_MANAGER)
def finance_view(request):
    invoices = Invoice.objects.select_related("organization", "project").all()
    organizations = ClientOrganization.objects.all()
    if request.method == "POST":
        org_id = request.POST.get("organization_id")
        currency = request.POST.get("currency_code", "INR")
        amount = request.POST.get("amount", "0")
        if org_id and amount:
            org = get_object_or_404(ClientOrganization, pk=org_id)
            with transaction.atomic():
                year = timezone.now().year
                seq = Invoice.objects.filter(invoice_number__startswith=f"VMD/INV/{year}/").count() + 1
                inv = Invoice.objects.create(
                    invoice_number=f"VMD/INV/{year}/{seq:03d}",
                    organization=org,
                    currency_code=currency,
                    amount=amount,
                )
                SystemAuditLog.objects.create(
                    actor=request.user,
                    action_type="INVOICE_ISSUED",
                    target_model="Invoice",
                    target_id=str(inv.id),
                    summary=f"Issued invoice {inv.invoice_number} ({inv.currency_code} {inv.amount})",
                    ip_address=request.META.get("REMOTE_ADDR"),
                )
            messages.success(request, f"Invoice {inv.invoice_number} issued.")
            return redirect("workspace_finance")
    return render(
        request,
        "workspace/finance.html",
        {
            "page_title": "Finance & Invoices | VMD Workspace",
            "invoices": invoices,
            "organizations": organizations,
            "quotations_count": Quotation.objects.count(),
        },
    )


@role_required(UserRole.FINANCE_MANAGER)
@require_POST
def mark_invoice_paid(request, invoice_id):
    with transaction.atomic():
        inv = get_object_or_404(Invoice.objects.select_for_update(), pk=invoice_id)
        if inv.status != Invoice.Status.PAID:
            inv.status = Invoice.Status.PAID
            inv.paid_at = timezone.now()
            inv.save(update_fields=["status", "paid_at"])
            SystemAuditLog.objects.create(
                actor=request.user,
                action_type="INVOICE_PAID",
                target_model="Invoice",
                target_id=str(inv.id),
                summary=f"Marked {inv.invoice_number} PAID",
                ip_address=request.META.get("REMOTE_ADDR"),
            )
            messages.success(request, f"{inv.invoice_number} marked as Paid.")
    return redirect("workspace_finance")


@staff_required
def support_desk_view(request):
    tickets = SupportTicket.objects.select_related("organization", "project").all()
    return render(
        request,
        "workspace/support_desk.html",
        {
            "page_title": "Support Desk | VMD Workspace",
            "tickets": tickets,
        },
    )


# ---------------- Tenant-Isolated Client & White-Label Partner Portal (/portal/) ----------------

@login_required
def portal_home(request):
    """Strictly tenant-isolated portal: clients see only their own organization's data."""
    if request.user.is_internal_staff:
        orgs = ClientOrganization.objects.all()
    else:
        orgs = ClientOrganization.objects.filter(portal_user=request.user)

    projects = Project.objects.filter(organization__in=orgs).prefetch_related("milestones")
    invoices = Invoice.objects.filter(organization__in=orgs)
    tickets = SupportTicket.objects.filter(organization__in=orgs)
    return render(
        request,
        "portal/dashboard.html",
        {
            "page_title": "Client & Partner Portal | VMD",
            "organizations": orgs,
            "projects": projects,
            "invoices": invoices,
            "tickets": tickets,
        },
    )


@login_required
@require_POST
def portal_approve_milestone(request, milestone_id):
    milestone = get_object_or_404(ProjectMilestone.objects.select_related("project__organization"), pk=milestone_id)
    org = milestone.project.organization
    if not request.user.is_internal_staff and org.portal_user_id != request.user.id:
        raise PermissionDenied("You cannot approve milestones outside your organization.")

    with transaction.atomic():
        milestone.status = ProjectMilestone.Status.APPROVED
        milestone.save(update_fields=["status"])
        SystemAuditLog.objects.create(
            actor=request.user,
            action_type="MILESTONE_APPROVED",
            target_model="ProjectMilestone",
            target_id=str(milestone.id),
            summary=f"Client approved milestone '{milestone.title}' ({milestone.project.code})",
            ip_address=request.META.get("REMOTE_ADDR"),
        )
    messages.success(request, f"Milestone '{milestone.title}' approved.")
    return redirect("portal_home")


@login_required
@require_POST
def portal_create_ticket(request):
    org_id = request.POST.get("organization_id")
    subject = request.POST.get("subject", "").strip()
    description = request.POST.get("description", "").strip()
    org = get_object_or_404(ClientOrganization, pk=org_id)
    if not request.user.is_internal_staff and org.portal_user_id != request.user.id:
        raise PermissionDenied("Cannot create tickets for another organization.")
    if subject and description:
        with transaction.atomic():
            seq = SupportTicket.objects.count() + 1001
            tkt = SupportTicket.objects.create(
                ticket_number=f"TKT-{seq}",
                organization=org,
                created_by=request.user,
                subject=subject,
                description=description,
            )
            SystemAuditLog.objects.create(
                actor=request.user,
                action_type="TICKET_CREATED",
                target_model="SupportTicket",
                target_id=str(tkt.id),
                summary=f"Portal ticket {tkt.ticket_number} opened by {request.user.username}",
                ip_address=request.META.get("REMOTE_ADDR"),
            )
        messages.success(request, f"Support ticket {tkt.ticket_number} submitted.")
    return redirect("portal_home")
