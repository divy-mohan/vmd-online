from django import forms
from .models import CrmLead, Quotation


class CrmLeadForm(forms.ModelForm):
    class Meta:
        model = CrmLead
        fields = [
            "contact_name",
            "company_name",
            "email",
            "phone_e164",
            "country_iso",
            "buyer_track",
            "pipeline_stage",
            "currency_code",
            "estimated_value",
            "notes",
        ]
        widgets = {
            "contact_name": forms.TextInput(attrs={"class": "form-control"}),
            "company_name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "phone_e164": forms.TextInput(attrs={"class": "form-control"}),
            "country_iso": forms.Select(choices=[("AE", "UAE"), ("US", "USA"), ("IN", "India"), ("OT", "Other")], attrs={"class": "form-select"}),
            "buyer_track": forms.TextInput(attrs={"class": "form-control"}),
            "pipeline_stage": forms.Select(attrs={"class": "form-select"}),
            "currency_code": forms.Select(choices=[("AED", "AED"), ("USD", "USD"), ("INR", "INR")], attrs={"class": "form-select"}),
            "estimated_value": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class QuotationForm(forms.ModelForm):
    class Meta:
        model = Quotation
        fields = [
            "lead",
            "title",
            "currency_code",
            "subtotal",
            "discount_amount",
            "tax_amount",
            "milestone_split",
            "scope_summary",
            "valid_until",
        ]
        widgets = {
            "lead": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., Custom Django SaaS MVP"}),
            "currency_code": forms.Select(choices=[("AED", "AED"), ("USD", "USD"), ("INR", "INR")], attrs={"class": "form-select"}),
            "subtotal": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "discount_amount": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "tax_amount": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "milestone_split": forms.TextInput(attrs={"class": "form-control"}),
            "scope_summary": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "valid_until": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }
