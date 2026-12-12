import uuid
from decimal import Decimal
from django.conf import settings
from django.db import models


class ClientOrganization(models.Model):
    """Client company or white-label agency partner isolated per tenant in /portal/."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=160)
    country_iso = models.CharField(max_length=4, default="IN", db_index=True)
    industry = models.CharField(max_length=100, blank=True, default="")
    primary_email = models.EmailField()
    phone_e164 = models.CharField(max_length=24, blank=True, default="")
    is_white_label_agency = models.BooleanField(default=False)
    portal_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="client_organizations",
        help_text="External Client Admin/Member account allowed to view this organization in /portal/.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.country_iso})"


class CrmLead(models.Model):
    """Country-wise sales pipeline lead converted from inbound enquiries or outbound outreach."""

    class Stage(models.TextChoices):
        NEW = "NEW", "New"
        QUALIFIED = "QUALIFIED", "Qualified"
        DISCOVERY = "DISCOVERY", "Discovery"
        PROPOSAL = "PROPOSAL", "Proposal Sent"
        NEGOTIATION = "NEGOTIATION", "Negotiation"
        WON = "WON", "Won"
        LOST = "LOST", "Lost"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source_enquiry = models.OneToOneField(
        "marketing.ConsultationEnquiry",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="crm_lead",
    )
    organization = models.ForeignKey(
        ClientOrganization,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="leads",
    )
    contact_name = models.CharField(max_length=160)
    company_name = models.CharField(max_length=160, blank=True, default="")
    email = models.EmailField(db_index=True)
    phone_e164 = models.CharField(max_length=24, blank=True, default="")
    country_iso = models.CharField(max_length=4, default="IN", db_index=True)
    buyer_track = models.CharField(max_length=40, default="GENERAL")
    pipeline_stage = models.CharField(max_length=20, choices=Stage.choices, default=Stage.NEW, db_index=True)
    currency_code = models.CharField(max_length=3, default="INR")
    estimated_value = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="assigned_leads",
    )
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"[{self.country_iso}] {self.contact_name} — {self.get_pipeline_stage_display()}"


class Quotation(models.Model):
    """Multi-currency formal quotation (VMDO/QUO/YYYY/NNN) supporting AED, USD, and INR."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SENT = "SENT", "Sent"
        ACCEPTED = "ACCEPTED", "Accepted"
        DECLINED = "DECLINED", "Declined"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quote_number = models.CharField(max_length=40, unique=True)
    lead = models.ForeignKey(CrmLead, on_delete=models.CASCADE, related_name="quotations")
    organization = models.ForeignKey(ClientOrganization, null=True, blank=True, on_delete=models.SET_NULL)
    title = models.CharField(max_length=180)
    currency_code = models.CharField(max_length=3, default="INR")
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    milestone_split = models.CharField(max_length=120, default="50% Advance / 50% Delivery")
    scope_summary = models.TextField(blank=True, default="")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT, db_index=True)
    valid_until = models.DateField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        self.total_amount = max(Decimal("0.00"), (self.subtotal - self.discount_amount) + self.tax_amount)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.quote_number} ({self.currency_code} {self.total_amount})"
