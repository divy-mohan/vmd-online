"""Internal VMD Country-Wise CRM & Quotation views."""
from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from apps.accounts.models import UserRole
from apps.accounts.permissions import role_required
from apps.core.models import SystemAuditLog
from apps.marketing.models import ConsultationEnquiry
from .forms import CrmLeadForm, QuotationForm
from .models import CrmLead, Quotation


@role_required(UserRole.SALES_MANAGER, UserRole.SALES_EXECUTIVE)
def crm_pipeline_view(request):
    country = request.GET.get("country", "ALL").upper()
    stage = request.GET.get("stage", "ALL").upper()

    leads = CrmLead.objects.select_related("assigned_to", "organization").all()
    if country in {"AE", "US", "IN"}:
        leads = leads.filter(country_iso=country)
    if stage in dict(CrmLead.Stage.choices):
        leads = leads.filter(pipeline_stage=stage)

    unconverted_enquiries = ConsultationEnquiry.objects.filter(crm_lead__isnull=True).order_by("-created_at")[:15]

    if request.method == "POST":
        form = CrmLeadForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                lead = form.save(commit=False)
                lead.assigned_to = request.user
                lead.save()
                SystemAuditLog.objects.create(
                    actor=request.user,
                    action_type="CRM_LEAD_CREATED",
                    target_model="CrmLead",
                    target_id=str(lead.id),
                    summary=f"Created CRM lead {lead.contact_name} ({lead.country_iso})",
                    ip_address=request.META.get("REMOTE_ADDR"),
                )
            messages.success(request, f"Lead '{lead.contact_name}' added to {lead.country_iso} pipeline.")
            return redirect("crm_pipeline")
    else:
        form = CrmLeadForm()

    return render(
        request,
        "workspace/crm_pipeline.html",
        {
            "page_title": "CRM Pipelines | VMD Workspace",
            "leads": leads,
            "unconverted_enquiries": unconverted_enquiries,
            "selected_country": country,
            "selected_stage": stage,
            "stage_choices": CrmLead.Stage.choices,
            "lead_form": form,
        },
    )


@role_required(UserRole.SALES_MANAGER, UserRole.SALES_EXECUTIVE)
@require_POST
def convert_enquiry_to_lead(request, enquiry_id):
    enquiry = get_object_or_404(ConsultationEnquiry, pk=enquiry_id)
    if hasattr(enquiry, "crm_lead"):
        messages.info(request, "This enquiry is already converted to a CRM lead.")
        return redirect("crm_pipeline")

    currency_map = {"AE": "AED", "US": "USD", "IN": "INR", "OT": "USD"}
    with transaction.atomic():
        lead = CrmLead.objects.create(
            source_enquiry=enquiry,
            contact_name=enquiry.full_name,
            company_name=enquiry.company_name,
            email=enquiry.email,
            phone_e164=enquiry.phone_e164,
            country_iso=enquiry.country_interest,
            buyer_track=enquiry.buyer_track,
            currency_code=currency_map.get(enquiry.country_interest, "INR"),
            assigned_to=request.user,
            notes=enquiry.message,
        )
        enquiry.status = ConsultationEnquiry.LeadStatus.QUALIFIED
        enquiry.save(update_fields=["status"])
        SystemAuditLog.objects.create(
            actor=request.user,
            action_type="ENQUIRY_CONVERTED",
            target_model="CrmLead",
            target_id=str(lead.id),
            summary=f"Converted ConsultationEnquiry {enquiry.id} into CRM lead",
            ip_address=request.META.get("REMOTE_ADDR"),
        )
    messages.success(request, f"Converted '{enquiry.full_name}' into {lead.country_iso} CRM pipeline.")
    return redirect("crm_pipeline")


@role_required(UserRole.SALES_MANAGER, UserRole.SALES_EXECUTIVE)
@require_POST
def update_lead_stage(request, lead_id):
    lead = get_object_or_404(CrmLead, pk=lead_id)
    new_stage = request.POST.get("pipeline_stage", "").upper()
    if new_stage in dict(CrmLead.Stage.choices):
        old_stage = lead.pipeline_stage
        with transaction.atomic():
            lead.pipeline_stage = new_stage
            lead.save(update_fields=["pipeline_stage", "updated_at"])
            SystemAuditLog.objects.create(
                actor=request.user,
                action_type="CRM_STAGE_UPDATED",
                target_model="CrmLead",
                target_id=str(lead.id),
                summary=f"Stage changed {old_stage} -> {new_stage} for {lead.contact_name}",
                ip_address=request.META.get("REMOTE_ADDR"),
            )
        messages.success(request, f"Updated stage to {lead.get_pipeline_stage_display()}.")
    return redirect("crm_pipeline")


@role_required(UserRole.SALES_MANAGER, UserRole.SALES_EXECUTIVE, UserRole.FINANCE_MANAGER)
def quotations_view(request):
    quotations = Quotation.objects.select_related("lead", "created_by").all()
    if request.method == "POST":
        form = QuotationForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                quote = form.save(commit=False)
                year = timezone.now().year
                seq = Quotation.objects.filter(quote_number__startswith=f"VMDO/QUO/{year}/").count() + 1
                quote.quote_number = f"VMDO/QUO/{year}/{seq:03d}"
                quote.created_by = request.user
                quote.total_amount = max(0, (quote.subtotal - quote.discount_amount) + quote.tax_amount)
                quote.save()
                SystemAuditLog.objects.create(
                    actor=request.user,
                    action_type="QUOTATION_CREATED",
                    target_model="Quotation",
                    target_id=str(quote.id),
                    summary=f"Created quotation {quote.quote_number} ({quote.currency_code} {quote.total_amount})",
                    ip_address=request.META.get("REMOTE_ADDR"),
                )
            messages.success(request, f"Quotation {quote.quote_number} generated.")
            return redirect("crm_quotations")
    else:
        form = QuotationForm()

    return render(
        request,
        "workspace/quotations.html",
        {
            "page_title": "Quotations (VMDO/QUO) | VMD Workspace",
            "quotations": quotations,
            "quote_form": form,
        },
    )
