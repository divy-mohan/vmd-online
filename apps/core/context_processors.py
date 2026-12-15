"""Global site metadata, verified legal registration details, and active BrandTheme tokens."""
from datetime import datetime
from django.conf import settings
from .cache import cached_get_or_load
from .models import BrandTheme, CountryConfig

DEFAULT_THEME = {
    "name": "Executive Obsidian & Indigo",
    "primary_hex": "#4F46E5",
    "primary_hover_hex": "#4338CA",
    "accent_hex": "#0D9488",
    "cta_warm_hex": "#F59E0B",
    "bg_canvas_hex": "#F8FAFC",
    "bg_dark_hex": "#0B1120",
    "heading_font": "Plus Jakarta Sans",
    "body_font": "Inter",
}

DEFAULT_COUNTRIES = [
    {
        "iso_code": "AE",
        "name": "United Arab Emirates",
        "currency_code": "AED",
        "currency_symbol": "AED",
        "dial_code": "+971",
        "timezone_label": "GST (UTC+4)",
        "overlap_window": "Full working-day overlap (IST is only +1.5h ahead of Dubai/Abu Dhabi)",
    },
    {
        "iso_code": "US",
        "name": "United States",
        "currency_code": "USD",
        "currency_symbol": "$",
        "dial_code": "+1",
        "timezone_label": "EST / CST / PST",
        "overlap_window": "Dedicated US Morning standup & overlap window (8:30 AM – 1:30 PM EST)",
    },
    {
        "iso_code": "IN",
        "name": "India",
        "currency_code": "INR",
        "currency_symbol": "₹",
        "dial_code": "+91",
        "timezone_label": "IST (UTC+5:30)",
        "overlap_window": "Headquarters delivery across Lucknow, Sitapur & pan-India remote pods",
    },
]


def _load_theme() -> dict:
    try:
        active = BrandTheme.objects.filter(is_active=True).first()
    except Exception:
        return DEFAULT_THEME
    if not active:
        return DEFAULT_THEME
    return {
        "name": active.name,
        "primary_hex": active.primary_hex,
        "primary_hover_hex": active.primary_hover_hex,
        "accent_hex": active.accent_hex,
        "cta_warm_hex": active.cta_warm_hex,
        "bg_canvas_hex": active.bg_canvas_hex,
        "bg_dark_hex": active.bg_dark_hex,
        "heading_font": active.heading_font,
        "body_font": active.body_font,
    }


def _load_countries() -> list[dict]:
    try:
        rows = list(
            CountryConfig.objects.filter(is_active=True)
            .order_by("sort_order", "name")
            .values(
                "iso_code",
                "name",
                "currency_code",
                "currency_symbol",
                "dial_code",
                "timezone_label",
                "overlap_window",
            )
        )
        return rows or DEFAULT_COUNTRIES
    except Exception:
        return DEFAULT_COUNTRIES


def site_context(request):
    """Provide verified company metadata, regional currency map, and centrally managed theme tokens."""
    theme = cached_get_or_load("vmd:active_theme:v1", _load_theme)
    countries = cached_get_or_load("vmd:country_configs:v1", _load_countries)
    return {
        "active_theme": theme,
        "vmd_countries": countries,
        "current_year": datetime.now().year,
        "vmd_brand": {
            "name": "VMD",
            "legal_name": "Vedmata Web Designing",
            "udyam_no": "UDYAM-UP-71-0027077",
            "incorporation_date": "22/08/2024",
            "domain": "https://vmdonline.in",
            "email_primary": "vedmatawebdesigning@gmail.com",
            "email_support": "vedmatawebdesigning@gmail.com",
            "phone_display": "+91-9506933715",
            "phone_tel": "+919506933715",
            "whatsapp_number": getattr(settings, "WHATSAPP_PRIMARY_NUMBER", "919506933715"),
            "lucknow_office": "Hazratganj, Lucknow, UP 226020, India",
            "sitapur_office": "01, Patel Vidya Mandir, Bhurkura, Maholi, NH 30, Sitapur, UP 261141, India",
            "tagline": "Your Digital Growth Partner",
            "sub_tagline": "Strategy, Design, Development, Marketing and Technology — All Under One Roof.",
            "pillars": ["Secure", "Scalable", "Professional", "Future-Ready"],
            "heritage": "Built by IITians — Quality • Trust • Excellence",
        },
        "pending_offers_count": _pending_offers_count(request),
    }


def _pending_offers_count(request) -> int:
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated or not getattr(user, "is_staff", False):
        return 0
    try:
        from apps.marketing.models import CareerApplication
        qs = CareerApplication.objects.filter(offer_letters__isnull=True)
        if not (user.is_superuser or user.role == "SUPER_ADMIN"):
            if user.role == "SALES_MANAGER":
                qs = qs.filter(role_applied__startswith="SALES")
            elif user.role == "PROJECT_MANAGER":
                qs = qs.exclude(role_applied__startswith="SALES")
            else:
                return 0
        return qs.count()
    except Exception:
        return 0
