from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin registration exposing VMD RBAC role and region attributes."""

    list_display = ("username", "email", "first_name", "last_name", "role", "country_iso", "is_staff")
    list_filter = ("role", "country_iso", "is_staff", "is_active")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("VMD Role & Region", {"fields": ("role", "phone_e164", "country_iso", "timezone_name", "is_mfa_enabled")}),
    )
