import uuid
from decimal import Decimal
from django.conf import settings
from django.db import models
from apps.crm.models import ClientOrganization


class Project(models.Model):
    """Client or white-label delivery project tracked with strict 3-revision governance."""

    class Status(models.TextChoices):
        DISCOVERY = "DISCOVERY", "Discovery"
        ACTIVE = "ACTIVE", "Active Sprint"
        QA = "QA", "QA & Staging"
        COMPLETED = "COMPLETED", "Completed"
        ON_HOLD = "ON_HOLD", "On Hold"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=32, unique=True)
    title = models.CharField(max_length=180)
    organization = models.ForeignKey(ClientOrganization, on_delete=models.CASCADE, related_name="projects")
    manager = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="managed_projects")
    division_slug = models.CharField(max_length=40, default="digital")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE, db_index=True)
    revision_limit = models.PositiveSmallIntegerField(default=3)
    revisions_used = models.PositiveSmallIntegerField(default=0)
    staging_url = models.URLField(blank=True, default="")
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.code} — {self.title}"


class ProjectMilestone(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        IN_REVIEW = "IN_REVIEW", "Ready for Client Review"
        APPROVED = "APPROVED", "Client Approved"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="milestones")
    title = models.CharField(max_length=160)
    due_date = models.DateField(null=True, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    currency_code = models.CharField(max_length=3, default="INR")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    deliverable_url = models.URLField(blank=True, default="")

    class Meta:
        ordering = ["due_date", "title"]

    def __str__(self) -> str:
        return f"{self.project.code}: {self.title}"


class Invoice(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        ISSUED = "ISSUED", "Issued"
        PAID = "PAID", "Paid"
        OVERDUE = "OVERDUE", "Overdue"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice_number = models.CharField(max_length=40, unique=True)
    organization = models.ForeignKey(ClientOrganization, on_delete=models.CASCADE, related_name="invoices")
    project = models.ForeignKey(Project, null=True, blank=True, on_delete=models.SET_NULL, related_name="invoices")
    currency_code = models.CharField(max_length=3, default="INR")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.ISSUED, db_index=True)
    due_date = models.DateField(null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.invoice_number} ({self.currency_code} {self.amount})"


class SupportTicket(models.Model):
    class Priority(models.TextChoices):
        LOW = "LOW", "Low"
        MEDIUM = "MEDIUM", "Medium"
        HIGH = "HIGH", "High"
        URGENT = "URGENT", "Urgent"

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        RESOLVED = "RESOLVED", "Resolved"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket_number = models.CharField(max_length=24, unique=True)
    organization = models.ForeignKey(ClientOrganization, on_delete=models.CASCADE, related_name="tickets")
    project = models.ForeignKey(Project, null=True, blank=True, on_delete=models.SET_NULL)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    subject = models.CharField(max_length=180)
    description = models.TextField()
    priority = models.CharField(max_length=16, choices=Priority.choices, default=Priority.MEDIUM)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.OPEN, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.ticket_number}: {self.subject}"


class OfferLetter(models.Model):
    """Editable in-house offer letter issued by Sales Manager / Admin to a CareerApplication."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SENT = "SENT", "Sent"
        ACCEPTED = "ACCEPTED", "Accepted"
        FAILED = "FAILED", "Send Failed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey(
        "marketing.CareerApplication",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="offer_letters",
    )
    candidate_name = models.CharField(max_length=160, blank=True, default="")
    candidate_email = models.EmailField(blank=True, default="")
    candidate_phone = models.CharField(max_length=32, blank=True, default="")
    candidate_address = models.CharField(max_length=240, blank=True, default="")
    daily_timings = models.CharField(max_length=160, blank=True, default="No Time Boundation (Available for meetings & important discussions)")
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="issued_offers",
    )
    role_title = models.CharField(max_length=160, default="Software Sales Executive")
    salary_text = models.CharField(max_length=160, help_text="e.g. INR 18,000/month + Performance Incentives")
    work_mode = models.CharField(max_length=80, default="Remote / Work From Home")
    joining_date = models.CharField(max_length=80, blank=True, default="Immediate / Within 7 Days")
    subject = models.CharField(max_length=200, default="Offer of Employment — VMD Online Services")
    body_text = models.TextField()
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT, db_index=True)
    email_error = models.TextField(blank=True, default="")
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Offer for {self.application.full_name} ({self.role_title})"


class EmployeeLoginRequest(models.Model):
    """Account creation request submitted by Sales Manager for Superuser approval."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending Approval"
        APPROVED = "APPROVED", "Approved & Created"
        REJECTED = "REJECTED", "Rejected"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="login_requests_sent",
    )
    full_name = models.CharField(max_length=160)
    username = models.CharField(max_length=150)
    email = models.EmailField(blank=True, default="")
    designation = models.CharField(max_length=64)
    temp_password = models.CharField(max_length=128)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING, db_index=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="login_requests_reviewed",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.username} ({self.designation}) — {self.get_status_display()}"


class SalesTarget(models.Model):
    """Practical sales targets & daily progress tracking for Sales Employees & Managers."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sales_targets",
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="targets_assigned",
    )
    period_label = models.CharField(max_length=60, default="This Month")
    calls_target = models.PositiveIntegerField(default=50)
    calls_done = models.PositiveIntegerField(default=0)
    demos_target = models.PositiveIntegerField(default=10)
    demos_done = models.PositiveIntegerField(default=0)
    deals_target = models.PositiveIntegerField(default=3)
    deals_done = models.PositiveIntegerField(default=0)
    revenue_target = models.DecimalField(max_digits=12, decimal_places=2, default=100000)
    revenue_done = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.CharField(max_length=240, blank=True, default="")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self) -> str:
        return f"{self.assigned_to.username} — {self.period_label}"


class EmployeePayoutDetail(models.Model):
    """Bank / UPI & National ID details submitted by an employee when accepting an Offer Letter."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    offer = models.OneToOneField(OfferLetter, on_delete=models.CASCADE, related_name="payout_detail")
    payout_mode = models.CharField(
        max_length=16,
        choices=[("BANK", "Bank Account"), ("UPI", "UPI")],
        default="BANK",
    )
    account_holder_name = models.CharField(max_length=160, blank=True, default="")
    account_type = models.CharField(
        max_length=24,
        choices=[("SAVINGS", "Savings Account"), ("CURRENT", "Current Account"), ("SALARY", "Salary Account")],
        default="SAVINGS",
    )
    bank_name = models.CharField(max_length=120, blank=True, default="")
    account_number = models.CharField(max_length=40, blank=True, default="")
    ifsc_code = models.CharField(max_length=20, blank=True, default="")
    upi_id = models.CharField(max_length=100, blank=True, default="")
    residence_country = models.CharField(max_length=80, default="India")
    national_id_file = models.FileField(upload_to="onboarding/ids/%Y/%m/", blank=True, null=True)
    pan_number = models.CharField(max_length=20, blank=True, default="")
    accepted_terms = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="verified_payouts",
    )
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Payout: {self.account_holder_name} ({self.bank_name})"


class SalesDiscussion(models.Model):
    """Focused client discussion & deal tracker for Software Sales Executives."""

    class Status(models.TextChoices):
        LEAD_CREATED = "LEAD_CREATED", "Lead Created"
        AGREED_SERVICE = "AGREED_SERVICE", "Agreed to Take Service"
        MEETING_DEMO = "MEETING_DEMO", "Meeting Scheduled for Demo"
        DEAL_SIGNED = "DEAL_SIGNED", "Deal Signed"
        PAYMENT_DONE = "PAYMENT_DONE", "Payment Done"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    executive = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sales_discussions",
    )
    client_name = models.CharField(max_length=160)
    client_phone = models.CharField(max_length=32)
    company_name = models.CharField(max_length=160, blank=True, default="")
    business_category = models.CharField(max_length=120, blank=True, default="")
    address = models.CharField(max_length=240, blank=True, default="")
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.AGREED_SERVICE, db_index=True)
    meeting_date = models.DateField(blank=True, null=True)
    deal_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    description = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.client_name} ({self.get_status_display()})"
