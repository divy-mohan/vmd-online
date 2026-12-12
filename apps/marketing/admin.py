from django.contrib import admin
from import_export.admin import ExportMixin
from import_export.resources import ModelResource
from .models import (
    CareerApplication,
    ConsultationEnquiry,
    InsightArticle,
    JobOpening,
    PortfolioProject,
    PricingTier,
    ServiceDivision,
    ServiceOffering,
)


class ConsultationEnquiryResource(ModelResource):
    class Meta:
        model = ConsultationEnquiry


@admin.register(ServiceDivision)
class ServiceDivisionAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "availability_status", "sort_order", "is_published")
    list_filter = ("availability_status", "is_published")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(ServiceOffering)
class ServiceOfferingAdmin(admin.ModelAdmin):
    list_display = ("title", "division", "is_productized", "availability_status", "sort_order")
    list_filter = ("division", "is_productized", "availability_status")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(PricingTier)
class PricingTierAdmin(admin.ModelAdmin):
    list_display = ("country_iso", "category", "tier_name", "price_display", "billing_cycle", "is_popular", "is_published")
    list_filter = ("country_iso", "category", "is_published")
    ordering = ("country_iso", "sort_order")


@admin.register(PortfolioProject)
class PortfolioProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "client_or_label", "record_type", "country_iso", "division_slug", "is_featured", "is_published")
    list_filter = ("record_type", "country_iso", "division_slug", "is_featured", "is_published")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(InsightArticle)
class InsightArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "target_country", "published_at", "is_published")
    list_filter = ("category", "target_country", "is_published")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(ConsultationEnquiry)
class ConsultationEnquiryAdmin(ExportMixin, admin.ModelAdmin):
    resource_class = ConsultationEnquiryResource
    list_display = ("full_name", "company_name", "email", "country_interest", "buyer_track", "status", "created_at")
    list_filter = ("country_interest", "buyer_track", "status", "created_at")
    search_fields = ("full_name", "company_name", "email", "phone_number")


@admin.register(CareerApplication)
class CareerApplicationAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "role_applied", "country_iso", "created_at")
    list_filter = ("role_applied", "country_iso")
    search_fields = ("full_name", "email")


@admin.register(JobOpening)
class JobOpeningAdmin(admin.ModelAdmin):
    list_display = ("title", "department", "work_mode", "location", "is_featured", "is_published", "created_at")
    list_filter = ("is_published", "is_featured", "department")
    search_fields = ("title", "department", "location")
    prepopulated_fields = {"slug": ("title",)}
