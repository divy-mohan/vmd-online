from django.contrib import admin
from .models import ClientOrganization, CrmLead, Quotation


@admin.register(ClientOrganization)
class ClientOrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "country_iso", "primary_email", "is_white_label_agency", "portal_user")
    list_filter = ("country_iso", "is_white_label_agency")
    search_fields = ("name", "primary_email")


@admin.register(CrmLead)
class CrmLeadAdmin(admin.ModelAdmin):
    list_display = ("contact_name", "company_name", "country_iso", "pipeline_stage", "currency_code", "estimated_value", "assigned_to")
    list_filter = ("country_iso", "pipeline_stage", "currency_code")
    search_fields = ("contact_name", "company_name", "email")


@admin.register(Quotation)
class QuotationAdmin(admin.ModelAdmin):
    list_display = ("quote_number", "title", "currency_code", "total_amount", "status", "created_at")
    list_filter = ("currency_code", "status")
    search_fields = ("quote_number", "title")
