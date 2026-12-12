"""Resilient cache helpers implementing TTL jitter and safe fallback."""
import random
from typing import Callable, TypeVar
from django.core.cache import cache

T = TypeVar("T")


def cached_get_or_load(key: str, loader: Callable[[], T], base_ttl: int = 300, jitter: int = 45) -> T:
    """Fetch value from cache or run loader safely with randomized TTL jitter."""
    try:
        hit = cache.get(key)
        if hit is not None:
            return hit
    except Exception:
        # Degrade safely to source loader without crashing HTTP requests if Redis is down.
        return loader()

    value = loader()
    try:
        ttl = base_ttl + random.randint(0, max(0, jitter))
        cache.set(key, value, timeout=ttl)
    except Exception:
        pass
    return value
