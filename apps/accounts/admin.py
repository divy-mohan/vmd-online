from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin registration exposing VMD RBAC role and region attributes."""

    list_display = ("username", "email", "first_name", "last_name", "role", "country_iso", "is_staff")
    list_filter = ("role", "country_iso", "is_staff", "is_active")
    actions = ["send_login_link_email"]
    fieldsets = BaseUserAdmin.fieldsets + (
        ("VMD Role & Region", {"fields": ("role", "phone_e164", "country_iso", "timezone_name", "is_mfa_enabled")}),
    )

    @admin.action(description="Send VMD WorkOS login link & new temp password to selected users")
    def send_login_link_email(self, request, queryset):
        from django.utils.crypto import get_random_string
        from .utils import send_welcome_credentials_email
        sent = 0
        for u in queryset:
            if u.email:
                temp_pw = get_random_string(10)
                u.set_password(temp_pw)
                u.save(update_fields=["password"])
                ok = send_welcome_credentials_email(
                    u,
                    temp_pw,
                    request.build_absolute_uri("/accounts/login/"),
                )
                if ok:
                    sent += 1
        self.message_user(request, f"Sent login credentials email to {sent} user(s).")

    def save_model(self, request, obj, form, change):
        raw_pw = form.cleaned_data.get("password1") or ""
        super().save_model(request, obj, form, change)
        if not change and raw_pw and obj.email:
            from .utils import send_welcome_credentials_email
            send_welcome_credentials_email(obj, raw_pw, request.build_absolute_uri("/accounts/login/"))
