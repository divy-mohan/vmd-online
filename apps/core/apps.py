from django.apps import AppConfig


class CoreConfig(AppConfig):
    """App configuration for shared VMD core primitives."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"
    verbose_name = "Core Configuration & Audit"
