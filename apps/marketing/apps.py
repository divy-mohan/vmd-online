from django.apps import AppConfig


class MarketingConfig(AppConfig):
    """App configuration for VMD public website and conversion funnels."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.marketing"
    verbose_name = "Public Marketing & Enquiries"
