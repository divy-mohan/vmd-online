from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.db.models import Q


class MultiFieldAuthBackend(ModelBackend):
    """Authenticate using username, email, or mobile number."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        if not username or not password:
            return None
        User = get_user_model()
        ident = username.strip()
        digits = "".join(ch for ch in ident if ch.isdigit())
        q = Q(username__iexact=ident) | Q(email__iexact=ident)
        if len(digits) >= 7:
            tail = digits[-10:] if len(digits) >= 10 else digits
            q |= Q(phone_e164__endswith=tail)
        user = User.objects.filter(q).first()
        if user and user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
