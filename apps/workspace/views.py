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
    is_super = request.user.is_superuser or request.user.role == UserRole.SUPER_ADMIN
    is_sales_mgr = request.user.role == UserRole.SALES_MANAGER
    recent_qs = SystemAuditLog.objects.select_related("actor").order_by("-created_at")
    if is_super:
        pass
    elif is_sales_mgr:
        from django.db.models import Q
        recent_qs = recent_qs.filter(Q(actor=request.user) | Q(actor__role__startswith="SALES"))
    else:
        recent_qs = recent_qs.filter(actor=request.user)
    recent_audit = recent_qs[:10]

    from .models import SalesTarget
    t_qs = SalesTarget.objects.all()
    if not is_super:
        t_qs = t_qs.filter(assigned_to__role__startswith="SALES") if is_sales_mgr else t_qs.filter(assigned_to=request.user)
    rev_target = sum((t.revenue_target for t in t_qs), 0)
    rev_done = sum((t.revenue_done for t in t_qs), 0)
    pct = min(100, round((float(rev_done) / float(rev_target)) * 100)) if rev_target else 0
    if pct >= 100:
        motivation = "Outstanding! Target achieved — keep leading from the front!"
    elif pct >= 50:
        motivation = "Great momentum! You're more than halfway to your goal!"
    elif pct > 0:
        motivation = "Strong start! Every call and demo moves you closer!"
    else:
        motivation = "Ready to win today! Log your first discussion and build momentum."
    target_summary = {"target": rev_target, "done": rev_done, "pct": pct, "motivation": motivation}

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
            "target_summary": target_summary,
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


def _default_offer_body(name: str, address: str, role_title: str, salary_text: str, work_mode: str, joining_date: str, daily_timings: str, notice_period: str = "15 Days") -> str:
    from .models import OfferLetter
    now = timezone.localtime()
    today_str = now.strftime("%d/%m/%Y")
    m_char = now.strftime("%B")[0].upper()
    w_char = now.strftime("%A")[0].upper()
    d_str = now.strftime("%d")
    seq = OfferLetter.objects.count() + 1
    offer_code = f"VMD/HR/{now.year}/{m_char}{w_char}{d_str}{seq:02d}"
    return (
        f"VMD ONLINE SOLUTIONS\n"
        f"OFFER LETTER\n\n"
        f"Date: {today_str}\n"
        f"Offer Letter ID: {offer_code}\n\n"
        f"To,\n{name}\n{address or 'India'}\n\n"
        f"Subject: Offer of Employment – {role_title}\n\n"
        f"Dear {name},\n\n"
        f"We are pleased to offer you the position of {role_title} at VMD Online Solutions. "
        f"We believe your skills, communication abilities, and enthusiasm will contribute to the growth and success of our organization.\n\n"
        f"1. Position Details\n"
        f"- Company Name: VMD Online Solutions\n"
        f"- Designation: {role_title}\n"
        f"- Department: Sales & Business Development\n"
        f"- Employment Type: Full-Time\n"
        f"- Joining Date: {joining_date}\n"
        f"- Reporting To: Sales Manager / Business Development Manager\n"
        f"- Work Location: {work_mode}\n"
        f"- Daily Timings: {daily_timings}\n\n"
        f"2. Salary Structure\n"
        f"- Minimum Monthly Sales Target: 3 Successful Sales\n"
        f"- Monthly Salary: {salary_text} (upon achieving the minimum target of 3 sales per month)\n"
        f"- Below Target (< 3 Sales): ₹5,000 per successful sale\n"
        f"- Additional Sales: Performance-Based Incentives as per company policy\n"
        f"- Sales will be considered successful after confirmation and approval by the company.\n\n"
        f"3. Roles & Responsibilities\n"
        f"1. Generating potential leads through various platforms.\n"
        f"2. Contacting prospective clients through calls, WhatsApp, email, and other channels.\n"
        f"3. Promoting digital services (website development, software solutions, CRM, ERP, IT services).\n"
        f"4. Understanding client requirements, scheduling demo meetings, and following up.\n"
        f"5. Converting leads into successful sales and maintaining accurate sales reports.\n\n"
        f"4. Terms & Conditions\n"
        f"1. Notice Period: {notice_period} prior written notice is required from either side.\n"
        f"2. Maintain professional communication with clients and follow company guidelines.\n"
        f"3. Client information and company data must remain strictly confidential.\n"
        f"4. Any changes to salary, incentives, or employment conditions will be communicated officially.\n\n"
        f"Please reply to vedmatawebdesigning@gmail.com or WhatsApp +91-9506933715 to confirm acceptance.\n\n"
        f"Warm regards,\nVMD Online Solutions\nhttps://vmdonline.in"
    )


@staff_required
def mark_app_seen_api(request, app_id):
    """Mark a CareerApplication as seen when a manager clicks View."""
    from django.http import JsonResponse
    from apps.marketing.models import CareerApplication

    CareerApplication.objects.filter(id=app_id, is_seen=False).update(is_seen=True)
    return JsonResponse({"ok": True})


@role_required(UserRole.SUPER_ADMIN, UserRole.SALES_MANAGER, UserRole.PROJECT_MANAGER)
def offers_list_view(request):
    """Hierarchy-scoped job applications & offer letters for Managers and Superuser."""
    from apps.marketing.models import CareerApplication
    from .models import EmployeePayoutDetail, OfferLetter

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "set_app_status":
            app_obj = get_object_or_404(CareerApplication, id=request.POST.get("app_id"))
            new_st = request.POST.get("app_status", "SHORTLISTED")
            if new_st in ("NEW", "SHORTLISTED", "REJECTED"):
                app_obj.status = new_st
                app_obj.save(update_fields=["status"])
                messages.success(request, f"{app_obj.full_name} marked as {app_obj.get_status_display()}.")
            return redirect("workspace_offers")
        if action == "delete_draft":
            o = get_object_or_404(OfferLetter, id=request.POST.get("offer_id"), status=OfferLetter.Status.DRAFT)
            o.delete()
            messages.info(request, "Draft offer letter deleted.")
            return redirect("workspace_offers")
        if action == "verify_payout":
            payout = get_object_or_404(EmployeePayoutDetail, id=request.POST.get("payout_id"))
            payout.is_verified = True
            payout.verified_by = request.user
            payout.save(update_fields=["is_verified", "verified_by"])
            messages.success(request, f"Verified payout profile for {payout.account_holder_name}.")
            return redirect("workspace_offers")
        if action == "create_direct":
            cname = (request.POST.get("candidate_name") or "").strip()
            cemail = (request.POST.get("candidate_email") or "").strip()
            cphone = (request.POST.get("candidate_phone") or "").strip()
            caddr = (request.POST.get("candidate_address") or "").strip()
            role_title = (request.POST.get("role_title") or "Sales Executive").strip()
            salary_text = (request.POST.get("salary_text") or "₹20,000/month").strip()
            work_mode = (request.POST.get("work_mode") or "Remote / WFH").strip()
            joining_date = (request.POST.get("joining_date") or "Immediate").strip()
            notice_period = (request.POST.get("notice_period") or "15 Days").strip()
            no_bound = request.POST.get("no_time_bound") == "1"
            daily_timings = (
                "No Time Boundation (Must be available for meetings and important discussions)"
                if no_bound
                else (request.POST.get("daily_timings") or "10:00 AM – 6:00 PM").strip()
            )
            if not cname or not cemail:
                messages.error(request, "Candidate name and email are required.")
            else:
                offer = OfferLetter.objects.create(
                    issued_by=request.user,
                    candidate_name=cname,
                    candidate_email=cemail,
                    candidate_phone=cphone,
                    candidate_address=caddr,
                    role_title=role_title,
                    salary_text=salary_text,
                    work_mode=work_mode,
                    joining_date=joining_date,
                    daily_timings=daily_timings,
                    subject=f"Offer of Employment – {role_title} | VMD Online Solutions",
                    body_text=_default_offer_body(cname, caddr, role_title, salary_text, work_mode, joining_date, daily_timings, notice_period),
                )
                return redirect("workspace_offer_edit", offer_id=offer.id)

    applications = CareerApplication.objects.order_by("-created_at")
    offers = OfferLetter.objects.select_related("application", "issued_by", "payout_detail").order_by("-created_at")
    if not (request.user.is_superuser or request.user.role == UserRole.SUPER_ADMIN):
        if request.user.role == UserRole.SALES_MANAGER:
            applications = applications.filter(role_applied__startswith="SALES")
            offers = offers.filter(issued_by__role__startswith="SALES")
        elif request.user.role == UserRole.PROJECT_MANAGER:
            applications = applications.exclude(role_applied__startswith="SALES")
            offers = offers.filter(issued_by=request.user)
    applications = applications[:100]
    offers = offers[:50]
    return render(
        request,
        "workspace/offers_list.html",
        {
            "page_title": "Offer Letters | VMD WorkOS",
            "applications": applications,
            "offers": offers,
        },
    )


@staff_required
def offer_create_view(request, application_id):
    """Step 1: Enter salary & role details, generate editable Offer Letter draft."""
    from apps.marketing.models import CareerApplication
    from .models import OfferLetter

    app = get_object_or_404(CareerApplication, id=application_id)
    if request.method == "POST":
        role_title = (request.POST.get("role_title") or "Software Sales Executive").strip()
        salary_text = (request.POST.get("salary_text") or "").strip()
        work_mode = (request.POST.get("work_mode") or "Remote / Work From Home").strip()
        joining_date = (request.POST.get("joining_date") or "Immediate / Within 7 Days").strip()
        if not salary_text:
            messages.error(request, "Please enter the salary / compensation before generating the offer letter.")
        else:
            offer = OfferLetter.objects.create(
                application=app,
                issued_by=request.user,
                role_title=role_title,
                salary_text=salary_text,
                work_mode=work_mode,
                joining_date=joining_date,
                subject=f"Offer of Employment — {role_title} | VMD Online Services",
                body_text=_default_offer_body(app.full_name, app.country_iso, role_title, salary_text, work_mode, joining_date, "No Time Boundation (Available for meetings & important discussions)"),
            )
            SystemAuditLog.objects.create(
                actor=request.user,
                action_type="OFFER_DRAFTED",
                target_model="OfferLetter",
                target_id=str(offer.id),
                summary=f"Offer letter drafted for {app.full_name} ({role_title})",
                ip_address=request.META.get("REMOTE_ADDR"),
            )
            return redirect("workspace_offer_edit", offer_id=offer.id)

    return render(
        request,
        "workspace/offer_editor.html",
        {
            "page_title": f"Prepare Offer — {app.full_name} | VMD WorkOS",
            "application": app,
            "offer": None,
        },
    )


@staff_required
def offer_edit_send_view(request, offer_id):
    """Step 2: Edit the generated Offer Letter and send via Gmail SMTP in one click."""
    from django.conf import settings
    from django.core.mail import EmailMultiAlternatives
    from django.utils.html import escape
    from .models import OfferLetter

    offer = get_object_or_404(OfferLetter.objects.select_related("application"), id=offer_id)
    if request.method == "POST":
        offer.subject = (request.POST.get("subject") or offer.subject).strip()
        offer.salary_text = (request.POST.get("salary_text") or offer.salary_text).strip()
        offer.body_text = (request.POST.get("body_text") or offer.body_text).strip()
        action = request.POST.get("action", "save")
        if action == "send":
            try:
                onboarding_url = request.build_absolute_uri(f"/onboarding/{offer.id}/")
                html_body = (
                    "<div style='font-family:Inter,Arial,sans-serif;max-width:620px;margin:0 auto;background:#ffffff;border:1px solid #e2e8f0;border-radius:10px;overflow:hidden;'>"
                    "<div style='background:#f8fafc;padding:18px 24px;color:#0b1120;border-bottom:1px solid #e2e8f0;'>"
                    "<img src='https://vmdonline.in/static/img/vmd-logo.png' alt='VMD Online' style='height:34px;width:auto;display:block;margin-bottom:8px;'>"
                    "<div style='font-size:17px;font-weight:700;color:#0b1120;'>Official Offer of Employment</div>"
                    "</div>"
                    "<div style='padding:22px 24px;color:#0f172a;font-size:14px;line-height:1.65;'>"
                    f"<div style='white-space:pre-line;'>{escape(offer.body_text)}</div>"
                    "<div style='margin-top:22px;padding:14px 16px;background:#eff6ff;border:1px solid #93c5fd;border-radius:8px;text-align:center;'>"
                    "<div style='font-weight:700;color:#1e3a8a;margin-bottom:8px;'>Accept Offer &amp; Submit Salary Details</div>"
                    "<div style='font-size:12px;color:#1e40af;margin-bottom:12px;'>If you accept this offer, please fill out the acceptance &amp; salary payout form below:</div>"
                    f"<a href='{onboarding_url}' style='display:inline-block;background:#1d4ed8;color:#ffffff;text-decoration:none;font-weight:600;padding:10px 22px;border-radius:999px;font-size:13px;'>"
                    "Accept Offer &amp; Fill Salary Form &rarr;</a>"
                    "</div></div>"
                    "<div style='padding:12px 24px;background:#f8fafc;color:#64748b;font-size:12px;text-align:center;border-top:1px solid #e2e8f0;'>"
                    "VMD Online Solutions &bull; https://vmdonline.in &bull; vedmatawebdesigning@gmail.com"
                    "</div></div>"
                )
                target_email = offer.candidate_email or (offer.application.email if offer.application else "")
                msg = EmailMultiAlternatives(
                    subject=offer.subject,
                    body=offer.body_text,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[target_email],
                    reply_to=["vedmatawebdesigning@gmail.com"],
                )
                msg.attach_alternative(html_body, "text/html")
                msg.send(fail_silently=False)
                # Second copy to official VMD email with issuer record
                issuer_name = request.user.first_name or request.user.username
                copy_msg = EmailMultiAlternatives(
                    subject=f"[Copy] {offer.subject} — Issued by {issuer_name}",
                    body=f"Issued by: {issuer_name} ({request.user.email})\nSent to: {target_email}\n\n{offer.body_text}",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=["vedmatawebdesigning@gmail.com"],
                )
                copy_msg.attach_alternative(html_body, "text/html")
                copy_msg.send(fail_silently=True)
                offer.status = OfferLetter.Status.SENT
                offer.sent_at = timezone.now()
                offer.email_error = ""
                offer.save()
                SystemAuditLog.objects.create(
                    actor=request.user,
                    action_type="OFFER_SENT",
                    target_model="OfferLetter",
                    target_id=str(offer.id),
                    summary=f"Offer letter sent to {target_email}",
                    ip_address=request.META.get("REMOTE_ADDR"),
                )
                messages.success(request, f"Offer letter sent to {target_email}!")
                return redirect("workspace_offers")
            except Exception as exc:
                offer.status = OfferLetter.Status.FAILED
                offer.email_error = str(exc)[:500]
                offer.save()
                messages.error(request, f"Email could not be sent (check .env Gmail SMTP settings): {exc}")
        else:
            offer.save()
            messages.success(request, "Offer letter draft saved.")

    cname = offer.candidate_name or (offer.application.full_name if offer.application else "Candidate")
    return render(
        request,
        "workspace/offer_editor.html",
        {
            "page_title": f"Edit & Send Offer — {cname} | VMD WorkOS",
            "application": offer.application,
            "offer": offer,
        },
    )


@role_required(UserRole.SUPER_ADMIN, UserRole.SALES_MANAGER, UserRole.SALES_EXECUTIVE)
def team_view(request):
    """Sales Managers request Sales-category employee logins; Sales Executives see their Sales Manager."""
    from django.contrib.auth import get_user_model
    from .models import EmployeeLoginRequest

    User = get_user_model()
    if request.user.role == UserRole.SALES_EXECUTIVE and not request.user.is_superuser:
        managers = User.objects.filter(is_staff=True, role=UserRole.SALES_MANAGER).order_by("first_name")
        return render(
            request,
            "workspace/team.html",
            {
                "page_title": "Sales Manager | VMD WorkOS",
                "is_executive_only": True,
                "managers": managers,
            },
        )
    sales_designations = [
        ("SALES_COMMISSION_IN", "Commission Sales Representative — India"),
        ("SALES_PARTNER_UAE", "Regional Sales Partner — UAE"),
        ("SALES_PARTNER_US", "Regional Sales Partner — USA"),
        (UserRole.SALES_EXECUTIVE.value, UserRole.SALES_EXECUTIVE.label),
    ]
    if request.user.is_superuser:
        sales_designations += [
            (r.value, r.label)
            for r in UserRole
            if r not in (UserRole.SUPER_ADMIN, UserRole.SALES_EXECUTIVE)
        ]
    if request.method == "POST":
        action = request.POST.get("action", "request")
        if action in ("approve", "reject") and request.user.is_superuser:
            req_obj = get_object_or_404(EmployeeLoginRequest, id=request.POST.get("request_id"))
            if action == "approve" and req_obj.status == EmployeeLoginRequest.Status.PENDING:
                if User.objects.filter(username__iexact=req_obj.username).exists():
                    messages.error(request, f"Username '{req_obj.username}' already exists.")
                else:
                    role_val = req_obj.designation if req_obj.designation in dict(UserRole.choices) else UserRole.SALES_EXECUTIVE
                    emp = User.objects.create_user(
                        username=req_obj.username,
                        email=req_obj.email,
                        password=req_obj.temp_password,
                        first_name=req_obj.full_name,
                        role=role_val,
                        is_staff=True,
                        is_superuser=False,
                    )
                    req_obj.status = EmployeeLoginRequest.Status.APPROVED
                    req_obj.reviewed_by = request.user
                    req_obj.save()
                    from apps.accounts.utils import send_welcome_credentials_email
                    send_welcome_credentials_email(
                        emp,
                        req_obj.temp_password,
                        request.build_absolute_uri("/accounts/login/"),
                    )
                    SystemAuditLog.objects.create(
                        actor=request.user,
                        action_type="EMPLOYEE_CREATED",
                        target_model="User",
                        target_id=str(emp.id),
                        summary=f"Approved & created '{emp.username}' ({req_obj.designation})",
                        ip_address=request.META.get("REMOTE_ADDR"),
                    )
                    messages.success(request, f"Approved & created login for {emp.username}.")
            elif action == "reject" and req_obj.status == EmployeeLoginRequest.Status.PENDING:
                req_obj.status = EmployeeLoginRequest.Status.REJECTED
                req_obj.reviewed_by = request.user
                req_obj.save()
                messages.info(request, f"Rejected login request for {req_obj.username}.")
            return redirect("workspace_team")

        username = (request.POST.get("username") or "").strip()
        email = (request.POST.get("email") or "").strip()
        full_name = (request.POST.get("first_name") or "").strip()
        password = (request.POST.get("password") or "").strip()
        designation = (request.POST.get("role") or "SALES_COMMISSION_IN").strip()
        if not username or not password:
            messages.error(request, "Username and password are required.")
        elif User.objects.filter(username__iexact=username).exists():
            messages.error(request, f"Username '{username}' already exists.")
        elif request.user.is_superuser:
            role_val = designation if designation in dict(UserRole.choices) else UserRole.SALES_EXECUTIVE
            emp = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=full_name or username,
                role=role_val,
                is_staff=True,
                is_superuser=False,
            )
            from apps.accounts.utils import send_welcome_credentials_email
            send_welcome_credentials_email(
                emp,
                password,
                request.build_absolute_uri("/accounts/login/"),
            )
            SystemAuditLog.objects.create(
                actor=request.user,
                action_type="EMPLOYEE_CREATED",
                target_model="User",
                target_id=str(emp.id),
                summary=f"Created '{emp.username}' ({designation}) directly by superuser {request.user.username}",
                ip_address=request.META.get("REMOTE_ADDR"),
            )
            messages.success(request, f"Account '{emp.username}' created & credentials emailed!")
            return redirect("workspace_team")
        else:
            req_obj = EmployeeLoginRequest.objects.create(
                requested_by=request.user,
                full_name=full_name or username,
                username=username,
                email=email,
                designation=designation,
                temp_password=password,
            )
            SystemAuditLog.objects.create(
                actor=request.user,
                action_type="EMPLOYEE_REQUESTED",
                target_model="EmployeeLoginRequest",
                target_id=str(req_obj.id),
                summary=f"Requested login '{username}' ({designation}) by {request.user.username}",
                ip_address=request.META.get("REMOTE_ADDR"),
            )
            messages.success(request, f"Login request for '{username}' sent to Superuser for approval.")
            return redirect("workspace_team")

    login_requests = EmployeeLoginRequest.objects.select_related("requested_by", "reviewed_by")
    team_members = User.objects.filter(is_staff=True).order_by("-date_joined")
    if not request.user.is_superuser:
        login_requests = login_requests.filter(requested_by=request.user)
        team_members = team_members.filter(role__startswith="SALES")
    login_requests = login_requests[:30]
    team_members = team_members[:50]
    return render(
        request,
        "workspace/team.html",
        {
            "page_title": "Team & Logins | VMD WorkOS",
            "team_members": team_members,
            "login_requests": login_requests,
            "allowed_roles": sales_designations,
        },
    )


@staff_required
def targets_view(request):
    """Practical Sales Targets & Daily Progress for Sales Managers and Sales Employees."""
    from decimal import Decimal
    from django.contrib.auth import get_user_model
    from .models import SalesTarget

    User = get_user_model()
    is_manager = request.user.is_superuser or request.user.role in (UserRole.SUPER_ADMIN, UserRole.SALES_MANAGER)

    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "assign" and is_manager:
            emp = get_object_or_404(User, id=request.POST.get("assigned_to"))
            SalesTarget.objects.create(
                assigned_to=emp,
                assigned_by=request.user,
                period_label=(request.POST.get("period_label") or "This Month").strip(),
                calls_target=int(request.POST.get("calls_target") or 50),
                demos_target=int(request.POST.get("demos_target") or 10),
                deals_target=int(request.POST.get("deals_target") or 3),
                revenue_target=Decimal(request.POST.get("revenue_target") or "100000"),
                notes=(request.POST.get("notes") or "").strip(),
            )
            messages.success(request, f"Target assigned to {emp.username}.")
        elif action in ("inc_call", "inc_demo", "inc_deal", "add_rev"):
            t = get_object_or_404(SalesTarget, id=request.POST.get("target_id"))
            if is_manager or t.assigned_to_id == request.user.id:
                if action == "inc_call":
                    SalesTarget.objects.filter(id=t.id).update(calls_done=F("calls_done") + 1)
                elif action == "inc_demo":
                    SalesTarget.objects.filter(id=t.id).update(demos_done=F("demos_done") + 1)
                elif action == "inc_deal":
                    SalesTarget.objects.filter(id=t.id).update(deals_done=F("deals_done") + 1)
                elif action == "add_rev":
                    amt = Decimal(request.POST.get("revenue_add") or "0")
                    if amt > 0:
                        SalesTarget.objects.filter(id=t.id).update(revenue_done=F("revenue_done") + amt)
                messages.success(request, "Progress updated!")
        return redirect("workspace_targets")

    targets = SalesTarget.objects.select_related("assigned_to", "assigned_by")
    if request.user.is_superuser or request.user.role == UserRole.SUPER_ADMIN:
        staff_users = User.objects.filter(is_staff=True).order_by("username")
    elif is_manager:
        targets = targets.filter(assigned_to__role__startswith="SALES")
        staff_users = User.objects.filter(is_staff=True, role=UserRole.SALES_EXECUTIVE).order_by("username")
    else:
        targets = targets.filter(assigned_to=request.user)
        staff_users = []
    return render(
        request,
        "workspace/targets.html",
        {
            "page_title": "Sales Targets | VMD WorkOS",
            "targets": targets[:40],
            "is_manager": is_manager,
            "staff_users": staff_users,
        },
    )


@staff_required
def change_password_view(request):
    """Allow any logged-in employee or manager to change their own password."""
    from django.contrib.auth import update_session_auth_hash

    if request.method == "POST":
        current_pw = request.POST.get("current_password") or ""
        new_pw = request.POST.get("new_password") or ""
        confirm_pw = request.POST.get("confirm_password") or ""
        if not request.user.check_password(current_pw):
            messages.error(request, "Current password is incorrect.")
        elif len(new_pw) < 8:
            messages.error(request, "New password must be at least 8 characters.")
        elif new_pw != confirm_pw:
            messages.error(request, "New password and confirmation do not match.")
        else:
            request.user.set_password(new_pw)
            request.user.save()
            update_session_auth_hash(request, request.user)
            from apps.accounts.utils import send_welcome_credentials_email
            send_welcome_credentials_email(
                request.user,
                new_pw,
                request.build_absolute_uri("/accounts/login/"),
            )
            SystemAuditLog.objects.create(
                actor=request.user,
                action_type="PASSWORD_CHANGED",
                target_model="User",
                target_id=str(request.user.id),
                summary=f"Password changed by {request.user.username}",
                ip_address=request.META.get("REMOTE_ADDR"),
            )
            messages.success(request, "Password updated successfully!")
            return redirect("workspace_password")

    return render(
        request,
        "workspace/change_password.html",
        {"page_title": "Change Password | VMD WorkOS"},
    )


@staff_required
def activity_logs_view(request):
    """Hierarchy-based logs: Superuser sees all; Sales Manager sees Sales team + own; Employee sees own."""
    is_super = request.user.is_superuser or request.user.role == UserRole.SUPER_ADMIN
    is_sales_mgr = request.user.role == UserRole.SALES_MANAGER
    logs = SystemAuditLog.objects.select_related("actor").order_by("-created_at")
    if is_super:
        pass
    elif is_sales_mgr:
        from django.db.models import Q
        logs = logs.filter(Q(actor=request.user) | Q(actor__role__startswith="SALES"))
    else:
        logs = logs.filter(actor=request.user)
    return render(
        request,
        "workspace/logs.html",
        {
            "page_title": "Activity Logs | VMD WorkOS",
            "logs": logs[:100],
            "is_manager": is_super or is_sales_mgr,
        },
    )


@staff_required
def check_username_api(request):
    """Live username availability check for /workspace/team/."""
    from django.contrib.auth import get_user_model
    from django.http import JsonResponse
    from .models import EmployeeLoginRequest

    username = (request.GET.get("username") or "").strip()
    if not username:
        return JsonResponse({"available": False, "message": ""})
    User = get_user_model()
    taken = User.objects.filter(username__iexact=username).exists() or EmployeeLoginRequest.objects.filter(
        username__iexact=username, status=EmployeeLoginRequest.Status.PENDING
    ).exists()
    return JsonResponse({"available": not taken})


@staff_required
def profile_view(request):
    """Employee/Manager profile: avatar upload, LinkedIn URL, and OTP-verified password update."""
    import secrets
    from django.conf import settings
    from django.contrib.auth import update_session_auth_hash
    from django.core.mail import EmailMultiAlternatives

    if request.method == "POST":
        action = request.POST.get("action", "profile")
        if action == "profile":
            if "avatar" in request.FILES:
                request.user.avatar = request.FILES["avatar"]
            request.user.linkedin_url = (request.POST.get("linkedin_url") or "").strip()
            request.user.save()
            messages.success(request, "Profile updated!")
        elif action == "send_otp":
            if not request.user.email:
                messages.error(request, "No email address on your account.")
            else:
                otp = f"{secrets.randbelow(900000) + 100000}"
                request.session["profile_pw_otp"] = otp
                msg = EmailMultiAlternatives(
                    subject="VMD WorkOS Password Reset Code",
                    body=f"Hello {request.user.first_name or request.user.username},\n\nYour 6-digit verification code is: {otp}",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[request.user.email],
                    reply_to=["vedmatawebdesigning@gmail.com"],
                )
                msg.send(fail_silently=True)
                messages.info(request, f"6-digit OTP sent to {request.user.email}.")
        elif action == "verify_otp_pw":
            otp = (request.POST.get("otp") or "").strip()
            new_pw = request.POST.get("new_password") or ""
            confirm_pw = request.POST.get("confirm_password") or ""
            expected = request.session.get("profile_pw_otp")
            if not expected or otp != expected:
                messages.error(request, "Invalid or expired OTP.")
            elif len(new_pw) < 8:
                messages.error(request, "Password must be at least 8 characters.")
            elif new_pw != confirm_pw:
                messages.error(request, "Passwords do not match.")
            else:
                request.user.set_password(new_pw)
                request.user.save(update_fields=["password"])
                update_session_auth_hash(request, request.user)
                request.session.pop("profile_pw_otp", None)
                SystemAuditLog.objects.create(
                    actor=request.user,
                    action_type="PASSWORD_CHANGED",
                    target_model="User",
                    target_id=str(request.user.id),
                    summary=f"Password updated via OTP by {request.user.username}",
                    ip_address=request.META.get("REMOTE_ADDR"),
                )
                messages.success(request, "Password updated via OTP!")
        return redirect("workspace_profile")

    return render(
        request,
        "workspace/profile.html",
        {"page_title": "My Profile | VMD WorkOS"},
    )


@staff_required
def discussions_view(request):
    """Focused Client Discussion & Deal Tracker for Software Sales Executives."""
    from decimal import Decimal
    from .models import SalesDiscussion

    is_manager = request.user.is_superuser or request.user.role in (UserRole.SUPER_ADMIN, UserRole.SALES_MANAGER)
    if request.method == "POST":
        action = request.POST.get("action", "create")
        if action == "delete_discussion" and request.user.is_superuser:
            d = get_object_or_404(SalesDiscussion, id=request.POST.get("discussion_id"))
            d.delete()
            messages.info(request, "Discussion deleted.")
            return redirect("workspace_discussions")
        if action == "update_status":
            d = get_object_or_404(SalesDiscussion, id=request.POST.get("discussion_id"))
            if d.executive_id == request.user.id or is_manager:
                new_st = (request.POST.get("status") or d.status).strip()
                if new_st == SalesDiscussion.Status.PAYMENT_DONE and not is_manager:
                    messages.error(request, "Only Sales Manager or Superuser can mark Payment Done.")
                else:
                    d.status = new_st
                    d.save(update_fields=["status"])
                    SystemAuditLog.objects.create(
                        actor=request.user,
                        action_type="DISCUSSION_STATUS_UPDATED",
                        target_model="SalesDiscussion",
                        target_id=str(d.id),
                        summary=f"Updated {d.client_name} status to {d.get_status_display()}",
                        ip_address=request.META.get("REMOTE_ADDR"),
                    )
                    messages.success(request, f"Status updated for {d.client_name}.")
            return redirect("workspace_discussions")
        if action == "mark_payment_done" and is_manager:
            d = get_object_or_404(SalesDiscussion, id=request.POST.get("discussion_id"))
            d.status = SalesDiscussion.Status.PAYMENT_DONE
            d.save(update_fields=["status"])
            SystemAuditLog.objects.create(
                actor=request.user,
                action_type="PAYMENT_DONE",
                target_model="SalesDiscussion",
                target_id=str(d.id),
                summary=f"Marked Payment Done for {d.client_name} ({d.deal_amount})",
                ip_address=request.META.get("REMOTE_ADDR"),
            )
            messages.success(request, f"Payment Done marked for {d.client_name}.")
            return redirect("workspace_discussions")

        client_name = (request.POST.get("client_name") or "").strip()
        client_phone = (request.POST.get("client_phone") or "").strip()
        company_name = (request.POST.get("company_name") or "").strip()
        business_category = (request.POST.get("business_category") or "").strip()
        address = (request.POST.get("address") or "").strip()
        status = (request.POST.get("status") or SalesDiscussion.Status.AGREED_SERVICE).strip()
        if status == SalesDiscussion.Status.PAYMENT_DONE and not is_manager:
            status = SalesDiscussion.Status.DEAL_SIGNED
        meeting_date = (request.POST.get("meeting_date") or "").strip() or None
        deal_amount = Decimal(request.POST.get("deal_amount") or "0")
        description = (request.POST.get("description") or "").strip()
        if not client_name or not client_phone:
            messages.error(request, "Client name and mobile number are required.")
        else:
            d = SalesDiscussion.objects.create(
                executive=request.user,
                client_name=client_name,
                client_phone=client_phone,
                company_name=company_name,
                business_category=business_category,
                address=address,
                status=status,
                meeting_date=meeting_date,
                deal_amount=deal_amount,
                description=description,
            )
            SystemAuditLog.objects.create(
                actor=request.user,
                action_type="DISCUSSION_LOGGED",
                target_model="SalesDiscussion",
                target_id=str(d.id),
                summary=f"Discussion with {client_name} ({d.get_status_display()}) — {deal_amount}",
                ip_address=request.META.get("REMOTE_ADDR"),
            )
            messages.success(request, f"Discussion with {client_name} saved!")
            return redirect("workspace_discussions")

    qs = SalesDiscussion.objects.select_related("executive")
    if not is_manager:
        qs = qs.filter(executive=request.user)
    status_choices = [
        (val, label)
        for val, label in SalesDiscussion.Status.choices
        if is_manager or val != SalesDiscussion.Status.PAYMENT_DONE
    ]
    return render(
        request,
        "workspace/discussions.html",
        {
            "page_title": "Sales Discussions | VMD WorkOS",
            "discussions": qs[:60],
            "status_choices": status_choices,
            "is_manager": is_manager,
        },
    )


@staff_required
def playbooks_view(request, slug=None):
    """Internal Sales Playbooks & Complete Feature Catalogues (staff-only, full unabridged content)."""
    import re
    from pathlib import Path
    from django.conf import settings

    playbooks = [
        {"slug": "edtech", "title": "VMD EducationOS", "subtitle": "Schools, Coaching & LMS", "icon": "bi-mortarboard", "html_file": "idea/VMD_EducationOS_Complete_Feature_Catalogue_and_Sales_Playbook.html", "template": "marketing/service_edtech.html"},
        {"slug": "health", "title": "VMD HealthOS", "subtitle": "Hospitals, UHID & LiveConnect AI", "icon": "bi-hospital", "html_file": "idea/VMD_HealthOS_LiveConnect_Sales_Presentation_Playbook.html", "template": "marketing/service_health.html"},
        {"slug": "realestate", "title": "VMD RealEstateOS", "subtitle": "Builders, CRM & WhatsApp AI", "icon": "bi-buildings", "html_file": "idea/VMD_RealEstateOS_Complete_Features_Golden_WhatsApp_AI_Sales_Playbook.html", "template": "marketing/service_realestate.html"},
        {"slug": "commerce", "title": "VMD E-Commerce OS", "subtitle": "D2C Storefront & Cart AI", "icon": "bi-shop", "html_file": "idea/VMD_CommerceOS_Complete_Features_Golden_AI_WhatsApp_Sales_Playbook.html", "template": "marketing/service_commerce.html"},
        {"slug": "guest-experience", "title": "Guest Experience Suite", "subtitle": "StayOS, DineOS, VenueOS, TravelOS", "icon": "bi-cup-hot", "html_file": "idea/VMD_Guest_Experience_and_Operations_Suite_Complete_Catalogue_and_Sales_Playbook.html", "template": "marketing/service_guest_experience.html"},
    ]
    active = next((p for p in playbooks if p["slug"] == slug), None)
    if active:
        if active["html_file"]:
            fpath = Path(settings.BASE_DIR) / active["html_file"]
            if fpath.exists():
                raw = fpath.read_text(encoding="utf-8", errors="ignore")
                m = re.search(r"<body[^>]*>(.*)</body>", raw, flags=re.DOTALL | re.IGNORECASE)
                body_html = m.group(1) if m else raw
                return render(
                    request,
                    "workspace/playbook_detail.html",
                    {"page_title": f"{active['title']} Playbook | VMD WorkOS", "playbook": active, "body_html": body_html},
                )
        return render(request, active["template"], {"page_title": f"{active['title']} Playbook | VMD WorkOS"})
    return render(
        request,
        "workspace/playbooks.html",
        {"page_title": "Sales Playbooks | VMD WorkOS", "playbooks": playbooks},
    )
