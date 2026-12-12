"""Local development settings."""
from django.core.management.utils import get_random_secret_key
from .base import *  # noqa: F403, F401
from .base import env

SECRET_KEY = env("DJANGO_SECRET_KEY", default=f"dev-only-{get_random_secret_key()}")
DEBUG = env.bool("DJANGO_DEBUG", default=True)
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=["127.0.0.1", "localhost", "testserver"])
