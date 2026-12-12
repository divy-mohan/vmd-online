"""Role-Based Access Control (RBAC) decorators for VMD Workspace and Client Portal."""
from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from .models import UserRole


def staff_required(view_func):
    """Restrict access strictly to internal VMD staff roles (blocks CLIENT_ADMIN / CLIENT_MEMBER)."""

    @login_required
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not getattr(request.user, "is_internal_staff", False):
            raise PermissionDenied("Internal VMD staff access required.")
        return view_func(request, *args, **kwargs)

    return _wrapped


def role_required(*allowed_roles):
    """Restrict access to specific internal roles (Super Admin & Founder always permitted)."""

    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            user_role = getattr(request.user, "role", None)
            if user_role in {UserRole.SUPER_ADMIN, UserRole.FOUNDER_OWNER} or user_role in allowed_roles:
                return view_func(request, *args, **kwargs)
            raise PermissionDenied("Your role does not have permission for this module.")

        return _wrapped

    return decorator
