from django.contrib.auth.models import AbstractUser
from django.db import models


class UserRole(models.TextChoices):
    """12-role RBAC structure defined by VMD system architecture."""

    SUPER_ADMIN = "SUPER_ADMIN", "Super Admin"
    FOUNDER_OWNER = "FOUNDER_OWNER", "Founder / Owner"
    SALES_MANAGER = "SALES_MANAGER", "Sales Manager"
    SALES_EXECUTIVE = "SALES_EXECUTIVE", "Sales Executive"
    PROJECT_MANAGER = "PROJECT_MANAGER", "Project Manager"
    DEVELOPER = "DEVELOPER", "Developer"
    DESIGNER = "DESIGNER", "Designer"
    MARKETING_SPECIALIST = "MARKETING_SPECIALIST", "Marketing Specialist"
    FINANCE_MANAGER = "FINANCE_MANAGER", "Finance Manager"
    SUPPORT_EXECUTIVE = "SUPPORT_EXECUTIVE", "Support Executive"
    CLIENT_ADMIN = "CLIENT_ADMIN", "Client Admin"
    CLIENT_MEMBER = "CLIENT_MEMBER", "Client Member"


class User(AbstractUser):
    """Custom user model prepared for VMD Workspace and isolated Client Portal."""

    role = models.CharField(max_length=32, choices=UserRole.choices, default=UserRole.CLIENT_MEMBER, db_index=True)
    phone_e164 = models.CharField(max_length=20, blank=True, default="")
    country_iso = models.CharField(max_length=2, blank=True, default="IN", db_index=True)
    timezone_name = models.CharField(max_length=64, blank=True, default="Asia/Kolkata")
    is_mfa_enabled = models.BooleanField(default=False)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    linkedin_url = models.URLField(blank=True, default="")

    @property
    def is_internal_staff(self) -> bool:
        return self.role not in {UserRole.CLIENT_ADMIN, UserRole.CLIENT_MEMBER}

    def __str__(self) -> str:
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"
