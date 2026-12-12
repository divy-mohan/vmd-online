from django import forms
from .models import CareerApplication, ConsultationEnquiry

DIAL_CODE_CHOICES = [
    ("+971", "UAE (+971)"),
    ("+1", "USA / Canada (+1)"),
    ("+91", "India (+91)"),
    ("+44", "UK (+44)"),
    ("+61", "Australia (+61)"),
    ("+65", "Singapore (+65)"),
    ("+", "Other (+)"),
]

BUDGET_CHOICES = [
    ("", "Select approximate budget (optional)"),
    ("Under $1,500 / AED 5,500 / ₹50k", "Starter Scope (Under $1.5k / AED 5.5k / ₹50k)"),
    ("$1,500–$5,000 / AED 5.5k–18k / ₹50k–₹3L", "Growth Build ($1.5k–$5k / AED 5.5k–18k / ₹50k–₹3L)"),
    ("$5,000–$15,000+ / AED 18k+ / ₹3L+", "Custom SaaS / ERP ($5k–$15k+ / AED 18k+ / ₹3L+)"),
    ("Monthly Retainer / Dedicated Seat", "Monthly Retainer / Dedicated Virtual Resource"),
]

TIMELINE_CHOICES = [
    ("", "Target timeline (optional)"),
    ("Immediate (This Week)", "Immediate (This Week)"),
    ("Within 2–4 Weeks", "Within 2–4 Weeks"),
    ("1–3 Months", "1–3 Months"),
    ("Exploring Partnership", "Exploring Long-Term Agency Partnership"),
]


class ConsultationEnquiryForm(forms.ModelForm):
    """Accessible multi-country enquiry form supporting UAE, USA, and India buyers."""

    services_interested = forms.MultipleChoiceField(
        choices=ConsultationEnquiry.SERVICE_CHOICES,
        widget=forms.CheckboxSelectMultiple(attrs={"class": "vmd-check-input"}),
        required=False,
        label="Services / Divisions Needed",
    )
    country_dial_code = forms.ChoiceField(
        choices=DIAL_CODE_CHOICES,
        initial="+91",
        widget=forms.Select(attrs={"class": "form-select vmd-input"}),
    )
    budget_band = forms.ChoiceField(
        choices=BUDGET_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select vmd-input"}),
    )
    timeline = forms.ChoiceField(
        choices=TIMELINE_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select vmd-input"}),
    )
    # Lightweight honeypot field to filter automated bots without hostile CAPTCHAs.
    website_hp = forms.CharField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = ConsultationEnquiry
        fields = [
            "full_name",
            "company_name",
            "email",
            "country_interest",
            "country_dial_code",
            "phone_number",
            "buyer_track",
            "services_interested",
            "budget_band",
            "timeline",
            "message",
            "source_page",
        ]
        widgets = {
            "full_name": forms.TextInput(
                attrs={"class": "form-control vmd-input", "placeholder": "Your full name", "autocomplete": "name"}
            ),
            "company_name": forms.TextInput(
                attrs={"class": "form-control vmd-input", "placeholder": "Company or agency name", "autocomplete": "organization"}
            ),
            "email": forms.EmailInput(
                attrs={"class": "form-control vmd-input", "placeholder": "name@company.com", "autocomplete": "email"}
            ),
            "country_interest": forms.Select(attrs={"class": "form-select vmd-input"}),
            "phone_number": forms.TextInput(
                attrs={"class": "form-control vmd-input", "placeholder": "50 123 4567", "autocomplete": "tel-national"}
            ),
            "buyer_track": forms.Select(attrs={"class": "form-select vmd-input"}),
            "message": forms.Textarea(
                attrs={"class": "form-control vmd-input", "rows": 4, "placeholder": "Briefly describe your goals, deliverables, or partnership needs."}
            ),
            "source_page": forms.HiddenInput(),
        }

    def clean_website_hp(self):
        if self.cleaned_data.get("website_hp"):
            raise forms.ValidationError("Invalid automated submission detected.")
        return ""

    def clean_phone_number(self):
        raw = self.cleaned_data.get("phone_number", "").strip()
        digits = "".join(ch for ch in raw if ch.isdigit())
        if len(digits) < 7 or len(digits) > 15:
            raise forms.ValidationError("Please enter a valid international phone number containing 7 to 15 digits.")
        return raw

    def clean_services_interested(self):
        return self.cleaned_data.get("services_interested") or ["digital"]


class CareerApplicationForm(forms.ModelForm):
    """Accessible application form for engineering, creative, and regional sales roles."""

    def __init__(self, *args, min_age: int = 18, **kwargs):
        self.min_age = min_age
        super().__init__(*args, **kwargs)

    class Meta:
        model = CareerApplication
        fields = ["full_name", "email", "phone_number", "gender", "date_of_birth", "country_iso", "role_applied", "resume", "portfolio_url", "experience_summary"]
        widgets = {
            "full_name": forms.TextInput(attrs={"class": "form-control vmd-input", "placeholder": "Full name"}),
            "email": forms.EmailInput(attrs={"class": "form-control vmd-input", "placeholder": "you@domain.com"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control vmd-input", "placeholder": "+91 95069 33715"}),
            "gender": forms.Select(attrs={"class": "form-select vmd-input"}),
            "date_of_birth": forms.DateInput(attrs={"class": "form-control vmd-input", "type": "date"}),
            "country_iso": forms.TextInput(attrs={"class": "form-control vmd-input", "placeholder": "IN / AE / US"}),
            "role_applied": forms.Select(attrs={"class": "form-select vmd-input"}),
            "resume": forms.ClearableFileInput(attrs={"class": "form-control vmd-input", "accept": ".pdf,image/*"}),
            "portfolio_url": forms.URLInput(attrs={"class": "form-control vmd-input", "placeholder": "https://linkedin.com/in/... or portfolio URL"}),
            "experience_summary": forms.Textarea(attrs={"class": "form-control vmd-input", "rows": 3, "placeholder": "Brief note (optional)"}),
        }

    def clean_date_of_birth(self):
        dob = self.cleaned_data.get("date_of_birth")
        if not dob:
            return dob
        from datetime import date
        today = date.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        if age < self.min_age:
            raise forms.ValidationError(f"Minimum age required is {self.min_age} years.")
        return dob

    def clean_resume(self):
        f = self.cleaned_data.get("resume")
        if not f:
            return f
        name = (f.name or "").lower()
        if name.endswith((".doc", ".docx", ".exe", ".sh", ".bat", ".js", ".php")):
            raise forms.ValidationError("DOC/DOCX and script files are not allowed. Upload a PDF or Image.")
        head = f.read(16)
        f.seek(0)
        if name.endswith(".pdf") or head.startswith(b"%PDF-"):
            if not head.startswith(b"%PDF-"):
                raise forms.ValidationError("Invalid PDF file.")
            if f.size > 5 * 1024 * 1024:
                raise forms.ValidationError("PDF resume must be under 5 MB.")
            return f
        try:
            import io
            from PIL import Image
            from django.core.files.uploadedfile import InMemoryUploadedFile
            img = Image.open(f)
            img.verify()
            f.seek(0)
            if f.size <= 5 * 1024 * 1024:
                return f
            img = Image.open(f).convert("RGB")
            buf = io.BytesIO()
            for q in (92, 85, 78, 70, 60, 50):
                buf.seek(0)
                buf.truncate()
                img.save(buf, format="JPEG", quality=q, optimize=True)
                if buf.tell() <= 5 * 1024 * 1024:
                    break
            buf.seek(0)
            return InMemoryUploadedFile(buf, "resume", f"{name.rsplit('.', 1)[0]}.jpg", "image/jpeg", buf.getbuffer().nbytes, None)
        except Exception:
            raise forms.ValidationError("Only valid PDF or Image files are allowed.")

    def clean_phone_number(self):
        import re
        raw = re.sub(r"[\s\-()]+", "", self.cleaned_data.get("phone_number") or "")
        if raw and not raw.startswith("+"):
            raw = "+91" + raw if len(raw) == 10 else "+" + raw
        return raw
