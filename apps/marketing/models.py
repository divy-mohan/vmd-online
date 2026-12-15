import uuid
from django.core.cache import cache
from django.core.validators import RegexValidator
from django.db import models, transaction
from django.utils import timezone

INTERNATIONAL_PHONE_VALIDATOR = RegexValidator(
    regex=r"^\+?[0-9\-\s\(\)]{7,20}$",
    message="Enter a valid international phone number (7 to 15 digits).",
)


class AvailabilityStatus(models.TextChoices):
    AVAILABLE = "AVAILABLE", "Available Now"
    PARTNER_STAGED = "PARTNER_STAGED", "Staged / Partner-Supported"


class ServiceDivision(models.Model):
    """Six core VMD service divisions (Strategy, Creative, Digital, Technology, Growth, Managed Services)."""

    slug = models.SlugField(max_length=64, unique=True)
    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=100)
    tagline = models.CharField(max_length=160)
    short_summary = models.TextField()
    problem_solved = models.TextField()
    ideal_for = models.TextField()
    deliverables = models.JSONField(default=list)
    process_steps = models.JSONField(default=list)
    faq_items = models.JSONField(default=list, blank=True)
    faq_items = models.JSONField(default=list)
    availability_status = models.CharField(
        max_length=20,
        choices=AvailabilityStatus.choices,
        default=AvailabilityStatus.AVAILABLE,
    )
    availability_note = models.CharField(max_length=200, blank=True, default="")
    icon_class = models.CharField(max_length=64, default="bi-layers")
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["sort_order", "name"]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        transaction.on_commit(lambda: cache.delete("vmd:divisions:v1"))

    @property
    def summary(self) -> str:
        return self.short_summary

    def __str__(self) -> str:
        return self.name


class ServiceOffering(models.Model):
    """Granular capabilities and productized offers within each division."""

    division = models.ForeignKey(ServiceDivision, on_delete=models.CASCADE, related_name="offerings")
    slug = models.SlugField(max_length=80, unique=True)
    title = models.CharField(max_length=120)
    summary = models.TextField()
    deliverables = models.JSONField(default=list)
    availability_status = models.CharField(
        max_length=20,
        choices=AvailabilityStatus.choices,
        default=AvailabilityStatus.AVAILABLE,
    )
    is_productized = models.BooleanField(default=False)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "title"]

    def __str__(self) -> str:
        return f"{self.division.name} — {self.title}"


class PricingTier(models.Model):
    """DB-configurable regional pricing across UAE (AED), USA (USD), and India (INR)."""

    class Category(models.TextChoices):
        WEBSITE = "WEBSITE", "Websites & Digital"
        SOFTWARE = "SOFTWARE", "Custom Software & SaaS"
        CREATIVE = "CREATIVE", "Brand & Creative"
        GROWTH = "GROWTH", "SEO & Growth Retainers"
        DEDICATED = "DEDICATED", "Dedicated Resources"
        WHITE_LABEL = "WHITE_LABEL", "White-Label Agency Pods"
        MANAGED = "MANAGED", "Managed Infrastructure & Care"
        PRODUCT = "PRODUCT", "Vertical Solutions (EduCore OS)"

    country_iso = models.CharField(max_length=2, db_index=True)  # AE, US, IN
    category = models.CharField(max_length=20, choices=Category.choices, db_index=True)
    tier_name = models.CharField(max_length=100)
    subtitle = models.CharField(max_length=160)
    currency_code = models.CharField(max_length=3)  # AED, USD, INR
    price_display = models.CharField(max_length=64)  # e.g., "AED 6,500" or "$2,800"
    billing_cycle = models.CharField(max_length=40, default="One-Time / Milestone")
    features = models.JSONField(default=list)
    is_popular = models.BooleanField(default=False)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["country_iso", "sort_order", "id"]
        indexes = [models.Index(fields=["country_iso", "category", "is_published"])]

    def __str__(self) -> str:
        return f"[{self.country_iso}] {self.tier_name} ({self.price_display})"


class PortfolioProject(models.Model):
    """Strictly truthful portfolio separating verified live builds, anonymized client builds, and labeled blueprints."""

    class RecordType(models.TextChoices):
        VERIFIED_LIVE = "VERIFIED_LIVE", "Verified Live Client Site"
        ANONYMIZED_CASE = "ANONYMIZED_CASE", "Verified Anonymized Delivery"
        ENGINEERING_BLUEPRINT = "ENGINEERING_BLUEPRINT", "Engineering Blueprint (Demo)"

    slug = models.SlugField(max_length=90, unique=True)
    title = models.CharField(max_length=140)
    client_or_label = models.CharField(max_length=140)
    live_url = models.URLField(blank=True, default="")
    country_iso = models.CharField(max_length=6, default="IN")
    division_slug = models.CharField(max_length=64, default="digital", db_index=True)
    industry = models.CharField(max_length=80, db_index=True)
    record_type = models.CharField(max_length=32, choices=RecordType.choices, db_index=True)
    summary = models.TextField()
    problem = models.TextField()
    solution = models.TextField()
    deliverables = models.JSONField(default=list)
    stack = models.JSONField(default=list)
    outcome_note = models.CharField(max_length=240)
    is_featured = models.BooleanField(default=False, db_index=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["sort_order", "title"]

    def __str__(self) -> str:
        return f"{self.title} ({self.get_record_type_display()})"


class InsightArticle(models.Model):
    """Editorial articles & technical guides supporting SEO and buyer trust."""

    slug = models.SlugField(max_length=100, unique=True)
    title = models.CharField(max_length=160)
    category = models.CharField(max_length=60, db_index=True)
    target_country = models.CharField(max_length=16, default="GLOBAL")
    excerpt = models.TextField()
    sections = models.JSONField(default=list)  # List of {"heading": ..., "body": ...}
    seo_title = models.CharField(max_length=160, blank=True, default="")
    seo_description = models.CharField(max_length=260, blank=True, default="")
    read_minutes = models.PositiveSmallIntegerField(default=5)
    author_name = models.CharField(max_length=80, default="Divya Mohan Singh")
    author_role = models.CharField(max_length=80, default="Founder & Lead Engineer")
    published_at = models.DateField(default=timezone.now)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["-published_at", "title"]

    def __str__(self) -> str:
        return self.title


class ConsultationEnquiry(models.Model):
    """International consultation & partnership enquiry feeding directly into Step 5 CRM pipelines."""

    class BuyerTrack(models.TextChoices):
        AGENCY_PARTNER = "AGENCY_PARTNER", "Digital / Marketing Agency (White-Label)"
        STARTUP_FOUNDER = "STARTUP_FOUNDER", "Startup Founder (SaaS / MVP)"
        SME_OWNER = "SME_OWNER", "SME / Business Modernization"
        EDUCORE_INSTITUTION = "EDUCORE_INSTITUTION", "School / Coaching Institute (EduCore OS)"
        DEDICATED_TEAM = "DEDICATED_TEAM", "Virtual Dedicated Designer / Developer"
        GENERAL = "GENERAL", "General Digital Enquiry"

    class CountryInterest(models.TextChoices):
        AE = "AE", "United Arab Emirates (UAE)"
        US = "US", "United States (USA)"
        IN = "IN", "India"
        OTHER = "OT", "Other International Market"

    class LeadStatus(models.TextChoices):
        NEW = "NEW", "New"
        QUALIFIED = "QUALIFIED", "Qualified"
        DISCOVERY = "DISCOVERY", "Discovery Scheduled"
        PROPOSAL = "PROPOSAL", "Proposal Sent"
        WON = "WON", "Won"
        LOST = "LOST", "Lost"

    SERVICE_CHOICES = [
        ("strategy", "VMD Strategy (Audits, Discovery & Architecture)"),
        ("creative", "VMD Creative (Branding, Logo & UI/UX)"),
        ("digital", "VMD Digital (Custom Websites, Landing Pages & E-Commerce)"),
        ("technology", "VMD Technology (Python/Django SaaS, CRM, ERP & APIs)"),
        ("growth", "VMD Growth (Technical SEO, Ads & CRO)"),
        ("managed", "VMD Managed Services (Hosting, Security & Care)"),
        ("white_label", "White-Label Agency Partnership"),
        ("dedicated", "Virtual Dedicated Resource / Team"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    full_name = models.CharField(max_length=160)
    company_name = models.CharField(max_length=160, blank=True, default="")
    email = models.EmailField(db_index=True)
    country_interest = models.CharField(max_length=4, choices=CountryInterest.choices, default=CountryInterest.IN, db_index=True)
    country_dial_code = models.CharField(max_length=8, default="+91")
    phone_number = models.CharField(max_length=20, validators=[INTERNATIONAL_PHONE_VALIDATOR])
    buyer_track = models.CharField(max_length=32, choices=BuyerTrack.choices, default=BuyerTrack.GENERAL, db_index=True)
    services_interested = models.JSONField(default=list)
    budget_band = models.CharField(max_length=80, blank=True, default="")
    timeline = models.CharField(max_length=80, blank=True, default="")
    message = models.TextField()
    source_page = models.CharField(max_length=120, blank=True, default="/contact/")
    status = models.CharField(max_length=20, choices=LeadStatus.choices, default=LeadStatus.NEW, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Consultation Enquiries"

    @property
    def phone_e164(self) -> str:
        digits = "".join(ch for ch in self.phone_number if ch.isdigit())
        return f"{self.country_dial_code} {digits}".strip()

    def __str__(self) -> str:
        return f"{self.full_name} ({self.country_interest} • {self.get_buyer_track_display()})"


class CareerApplication(models.Model):
    """Structured careers & commission partner application model."""

    class RoleChoice(models.TextChoices):
        PYTHON_DJANGO_DEV = "PYTHON_DJANGO_DEV", "Python / Django Developer"
        UI_UX_DESIGNER = "UI_UX_DESIGNER", "UI/UX & Brand Designer"
        GROWTH_SEO = "GROWTH_SEO", "SEO & Growth Specialist"
        SALES_PARTNER_UAE = "SALES_PARTNER_UAE", "Regional Sales Partner — UAE"
        SALES_PARTNER_US = "SALES_PARTNER_US", "Regional Sales Partner — USA"
        SALES_COMMISSION_IN = "SALES_COMMISSION_IN", "Commission Sales Representative — India"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    full_name = models.CharField(max_length=160)
    email = models.EmailField()
    phone_number = models.CharField(max_length=24, validators=[INTERNATIONAL_PHONE_VALIDATOR])
    gender = models.CharField(
        max_length=24,
        choices=[("Male", "Male"), ("Female", "Female"), ("Other", "Other"), ("Prefer not to say", "Prefer not to say")],
        blank=True,
        default="",
    )
    date_of_birth = models.DateField(blank=True, null=True)
    country_iso = models.CharField(max_length=8, default="IN")
    role_applied = models.CharField(max_length=32, choices=RoleChoice.choices, default=RoleChoice.PYTHON_DJANGO_DEV)
    portfolio_url = models.URLField(blank=True, default="")
    resume = models.FileField(upload_to="resumes/%Y/%m/", blank=True, null=True)
    experience_summary = models.TextField(blank=True, default="")
    status = models.CharField(
        max_length=20,
        choices=[("NEW", "New"), ("SHORTLISTED", "Shortlisted"), ("REJECTED", "Not Shortlisted")],
        default="NEW",
        db_index=True,
    )
    is_seen = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.full_name} — {self.get_role_applied_display()}"


class JobOpening(models.Model):
    """Dynamic career opening managed from Django Admin with Google Jobs JSON-LD SEO."""
    title = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    department = models.CharField(
        max_length=120,
        choices=[
            ("Sales & Business Development", "Sales & Business Development"),
            ("Web & Software Development", "Web & Software Development"),
            ("Design & Creative", "Design & Creative"),
            ("Marketing & SEO", "Marketing & SEO"),
            ("Operations & Finance", "Operations & Finance"),
        ],
        default="Sales & Business Development",
    )
    employment_type = models.CharField(max_length=40, default="FULL_TIME")
    work_mode = models.CharField(max_length=80, default="100% Remote / Work From Home")
    location = models.CharField(max_length=120, default="Pan India")
    experience_level = models.CharField(max_length=120, default="Freshers & Experienced")
    salary_display = models.CharField(max_length=120, default="₹20,000 / month + Uncapped Incentives")
    salary_min_inr = models.PositiveIntegerField(default=20000)
    salary_structure = models.TextField(blank=True, default="", help_text="Detailed salary & incentive structure")
    summary = models.TextField()
    responsibilities = models.TextField(help_text="One item per line")
    solutions_sold = models.TextField(blank=True, help_text="One item per line")
    is_published = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    resume_required = models.BooleanField(default=True, help_text="Require resume upload on this job's application form")
    min_age = models.PositiveSmallIntegerField(default=18, help_text="Minimum age in years required to apply")
    views_count = models.PositiveIntegerField(default=0, help_text="Total page visits")
    og_image = models.ImageField(upload_to="jobs/og/", blank=True, null=True, help_text="Optional share/OG image (auto-compressed)")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_featured", "-created_at"]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.og_image:
            try:
                from PIL import Image
                p = self.og_image.path
                img = Image.open(p).convert("RGB")
                img.thumbnail((1200, 630), Image.Resampling.LANCZOS)
                img.save(p, format="JPEG", quality=82, optimize=True)
            except Exception:
                pass

    def __str__(self) -> str:
        return self.title
