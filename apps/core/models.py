import uuid
from django.conf import settings
from django.core.cache import cache
from django.core.validators import RegexValidator
from django.db import models, transaction

HEX_VALIDATOR = RegexValidator(regex=r"^#[0-9A-Fa-f]{6}$", message="Use a valid 6-digit hex color (e.g. #4F46E5).")


class BrandTheme(models.Model):
    """Centrally configurable visual palette so the business owner can switch brand themes without editing CSS."""

    name = models.CharField(max_length=80, unique=True)
    is_active = models.BooleanField(default=False, db_index=True)

    primary_hex = models.CharField(max_length=7, default="#4F46E5", validators=[HEX_VALIDATOR])
    primary_hover_hex = models.CharField(max_length=7, default="#4338CA", validators=[HEX_VALIDATOR])
    accent_hex = models.CharField(max_length=7, default="#0D9488", validators=[HEX_VALIDATOR])
    cta_warm_hex = models.CharField(max_length=7, default="#F59E0B", validators=[HEX_VALIDATOR])
    bg_canvas_hex = models.CharField(max_length=7, default="#F8FAFC", validators=[HEX_VALIDATOR])
    bg_dark_hex = models.CharField(max_length=7, default="#0B1120", validators=[HEX_VALIDATOR])

    heading_font = models.CharField(max_length=80, default="Plus Jakarta Sans")
    body_font = models.CharField(max_length=80, default="Inter")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_active", "name"]

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if self.is_active:
                BrandTheme.objects.exclude(pk=self.pk).filter(is_active=True).update(is_active=False)
            super().save(*args, **kwargs)
            transaction.on_commit(lambda: cache.delete("vmd:active_theme:v1"))

    def __str__(self) -> str:
        return f"{self.name}{' [Active]' if self.is_active else ''}"


class CountryConfig(models.Model):
    """Country-specific currency, dial code, and time-zone configuration for UAE, USA, and India."""

    iso_code = models.CharField(max_length=2, unique=True)  # AE, US, IN
    name = models.CharField(max_length=80)
    currency_code = models.CharField(max_length=3)  # AED, USD, INR
    currency_symbol = models.CharField(max_length=6)
    dial_code = models.CharField(max_length=8)
    timezone_label = models.CharField(max_length=64)
    overlap_window = models.CharField(max_length=140)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["sort_order", "name"]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        transaction.on_commit(lambda: cache.delete("vmd:country_configs:v1"))

    def __str__(self) -> str:
        return f"{self.name} ({self.currency_code})"


class SystemAuditLog(models.Model):
    """Immutable audit log for configuration changes, inbound captures, and sensitive business actions."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="audit_logs",
    )
    action_type = models.CharField(max_length=64, db_index=True)
    target_model = models.CharField(max_length=64, db_index=True)
    target_id = models.CharField(max_length=64, blank=True, default="")
    summary = models.CharField(max_length=255)
    metadata = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["target_model", "target_id"])]

    def __str__(self) -> str:
        return f"{self.action_type}: {self.summary}"
