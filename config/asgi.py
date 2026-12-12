"""ASGI config for VMD project."""
import os
from django.core.asgi import get_asgi_application

env = os.environ.get("DJANGO_ENV", "dev").lower()
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.prod" if env == "prod" else "config.settings.dev")
application = get_asgi_application()
