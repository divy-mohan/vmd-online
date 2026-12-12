from django.contrib import admin
from .models import BrandTheme, CountryConfig, SystemAuditLog


@admin.register(BrandTheme)
class BrandThemeAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active", "primary_hex", "accent_hex", "cta_warm_hex", "updated_at")
    list_filter = ("is_active",)


@admin.register(CountryConfig)
class CountryConfigAdmin(admin.ModelAdmin):
    list_display = ("iso_code", "name", "currency_code", "dial_code", "sort_order", "is_active")
    list_filter = ("is_active",)
    ordering = ("sort_order",)


@admin.register(SystemAuditLog)
class SystemAuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "action_type", "target_model", "target_id", "actor", "summary")
    list_filter = ("action_type", "target_model")
    search_fields = ("summary", "target_id")
    readonly_fields = ("id", "actor", "action_type", "target_model", "target_id", "summary", "metadata", "ip_address", "created_at")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
