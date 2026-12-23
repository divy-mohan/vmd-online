"""Public marketing website views, country funnels, and consultation endpoint."""
from django.contrib import messages
from django.core.cache import cache
from django.db import transaction
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST
from apps.core.models import SystemAuditLog
from .forms import CareerApplicationForm, ConsultationEnquiryForm
from .models import (
    ConsultationEnquiry,
    InsightArticle,
    PortfolioProject,
    PricingTier,
    ServiceDivision,
)

COUNTRY_PAGE_DATA = {
    "uae": {
        "iso": "AE",
        "slug": "uae",
        "name": "United Arab Emirates",
        "currency": "AED",
        "dial": "+971",
        "title": "UAE Digital Agency & White-Label Tech Partner | VMD",
        "meta_description": (
            "VMD serves marketing agencies, real estate firms, and SMEs across Dubai, Abu Dhabi, "
            "and Sharjah with white-label Django development, luxury web design, CRM/ERP, and growth."
        ),
        "eyebrow": "Serving Dubai • Abu Dhabi • Sharjah (+1.5h IST/GST Overlap)",
        "headline": "High-Margin Digital Engineering & White-Label Delivery for UAE Agencies and Businesses.",
        "subheadline": (
            "Operate with an IIT Madras-led India engineering hub offering near-same-day GST/IST overlap — "
            "delivering fast web platforms, custom CRM/ERP, WhatsApp lead routing, and confidential agency capacity in AED."
        ),
        "honest_note": (
            "Engineering hub in India serving UAE clients remotely under strict NDA and milestone contracts "
            "(transparent cross-border structure — no misrepresented local branch)."
        ),
        "targets": [
            "Marketing & Branding Agencies needing confidential white-label engineering",
            "Real Estate Brokerages & Interior Studios requiring fast property showcases",
            "Trading Companies, Medical Clinics & Service SMEs modernizing CRM & workflows",
            "UAE Startups shipping scalable Python/Django backends & customer portals",
        ],
        "offers": [
            ("White-Label Agency Pod", "Confidential Python/Django, UI/UX & landing page builds delivered under your agency brand and NDA."),
            ("Real Estate & Corporate Web", "Sub-second mobile sites with instant WhatsApp lead routing and multilingual-ready architecture."),
            ("Custom CRM / ERP & Automation", "Eliminate scattered spreadsheets with bespoke operational dashboards, PDF quotes, and API sync."),
            ("SEO & Conversion Growth", "Technical SEO, structured schema, and conversion optimization tailored for competitive UAE search."),
        ],
        "buyer_track": ConsultationEnquiry.BuyerTrack.AGENCY_PARTNER,
        "default_services": ["white_label", "digital", "technology"],
    },
    "usa": {
        "iso": "US",
        "slug": "usa",
        "name": "United States",
        "currency": "USD",
        "dial": "+1",
        "title": "USA Dedicated Developers, White-Label Agency & SaaS Engineering | VMD",
        "meta_description": (
            "VMD partners with US digital agencies, SaaS startups, and SMEs across New York, Texas, "
            "Florida, and California for dedicated Python/Django engineers, MVPs, and API systems."
        ),
        "eyebrow": "Serving New York • Texas • Florida • California (US Morning Overlap)",
        "headline": "Senior Python/Django Engineering & White-Label Delivery — Without US Payroll Overhead.",
        "subheadline": (
            "Built by IITians for US digital agencies, SaaS founders, and growth SMEs. Ship production web apps, "
            "REST APIs, and dedicated engineering capacity under clear IP transfer and NDA."
        ),
        "honest_note": (
            "India-based engineering team operating dedicated US East/Central morning overlap windows "
            "with 100% IP transfer upon milestone clearance."
        ),
        "targets": [
            "US Digital & Creative Agencies scaling Python/Django & frontend delivery margins",
            "SaaS & Tech Founders transitioning from fragile prototypes to production Django/PostgreSQL",
            "E-Commerce & B2B Consultants automating APIs, CRM pipelines, and customer portals",
            "Growing SMEs needing managed hosting, security hardening, and conversion rebuilds",
        ],
        "offers": [
            ("Dedicated Python/Django Engineers", "Full-time or sprint capacity integrated directly into your Slack, GitHub, and standups."),
            ("SaaS MVP Engineering", "Auth, RBAC permissions, multi-currency billing webhooks, PostgreSQL architecture & automated tests."),
            ("White-Label Agency Fulfillment", "Fixed-scope or monthly capacity blocks with 48-hour estimation turnaround and zero end-client contact."),
            ("API & Legacy Modernization", "Clean integrations, database tuning, Redis caching, and ongoing managed infrastructure."),
        ],
        "buyer_track": ConsultationEnquiry.BuyerTrack.STARTUP_FOUNDER,
        "default_services": ["technology", "dedicated", "white_label"],
    },
    "india": {
        "iso": "IN",
        "slug": "india",
        "name": "India",
        "currency": "INR",
        "dial": "+91",
        "title": "India Digital Solutions, EduCore OS & Custom Django Software | VMD",
        "meta_description": (
            "MSME-registered & IIT-led digital engineering agency in India delivering EduCore OS for schools, "
            "custom Django ERP/CRM, business websites, and SEO with transparent INR billing."
        ),
        "eyebrow": "MSME Registered (UDYAM-UP-71-0027077) • Lucknow & Sitapur Engineering Base",
        "headline": "Production Websites, Custom ERP & EduCore OS Built for Growing Indian Organizations.",
        "subheadline": (
            "From high-ranking Django business platforms to EduCore OS for schools and coaching institutes — "
            "engineered with Razorpay/UPI readiness, hardened security, and zero template fragility."
        ),
        "honest_note": (
            "Registered Indian Micro Enterprise (Vedmata Web Designing) led by Divya Mohan Singh (IIT Madras) & "
            "Shreya Singh, issuing formal quotations and milestone agreements in INR."
        ),
        "targets": [
            "Schools & Coaching Institutes adopting EduCore OS (Website + Admissions + Fees + Parent Portal)",
            "Clinics & Healthcare Practices evaluating CareFlow OS OPD & queue workflows",
            "Real Estate, Manufacturing & Service SMEs automating CRM, inventory, and WhatsApp leads",
            "Indian Startups launching custom Django web platforms and mobile app APIs",
        ],
        "offers": [
            ("EduCore OS (Schools & Coaching)", "Unified student record across website CMS, online admissions, fee receipts, attendance alerts & parent portal."),
            ("Custom Django Websites & E-Commerce", "Lightning-fast mobile-first sites engineered in Python/Django with Razorpay/UPI & technical SEO."),
            ("Custom Business Automation & ERP", "Replace manual Excel registers with role-based internal portals, automated PDFs, and audit trails."),
            ("SEO & Local Search Growth", "On-page, technical & local SEO structured to capture organic high-intent Indian search traffic."),
        ],
        "buyer_track": ConsultationEnquiry.BuyerTrack.SME_OWNER,
        "default_services": ["digital", "technology", "growth"],
    },
}

BUYER_TRACK_ALIASES = {
    "agency": ConsultationEnquiry.BuyerTrack.AGENCY_PARTNER,
    "white-label": ConsultationEnquiry.BuyerTrack.AGENCY_PARTNER,
    "startup": ConsultationEnquiry.BuyerTrack.STARTUP_FOUNDER,
    "sme": ConsultationEnquiry.BuyerTrack.SME_OWNER,
    "educore": ConsultationEnquiry.BuyerTrack.EDUCORE_INSTITUTION,
    "dedicated": ConsultationEnquiry.BuyerTrack.DEDICATED_TEAM,
    "general": ConsultationEnquiry.BuyerTrack.GENERAL,
}

DIVISION_TO_SERVICE_KEY = {
    "strategy": "strategy",
    "creative": "creative",
    "digital": "digital",
    "technology": "technology",
    "growth": "growth",
    "managed-services": "managed",
}


def _check_rate_limit(request, bucket: str, limit: int = 25, window: int = 60) -> bool:
    """Best-effort fixed-window rate limiter on public form endpoints."""
    ip = request.META.get("REMOTE_ADDR") or "unknown"
    key = f"vmd:rl:{bucket}:{ip}"
    try:
        added = cache.add(key, 1, timeout=window)
        if added:
            return True
        count = cache.incr(key)
        return count <= limit
    except Exception:
        return True


def _enquiry_initial(
    country_iso: str = "IN",
    buyer_track: str = ConsultationEnquiry.BuyerTrack.GENERAL,
    source_page: str = "/",
    default_services: list | None = None,
    prefill_message: str = "",
) -> dict:
    dial_map = {"AE": "+971", "US": "+1", "IN": "+91", "OT": "+"}
    initial = {
        "country_interest": country_iso if country_iso in {"AE", "US", "IN", "OT"} else "IN",
        "country_dial_code": dial_map.get(country_iso, "+91"),
        "buyer_track": buyer_track,
        "source_page": source_page,
        "services_interested": default_services or [],
    }
    if prefill_message:
        initial["message"] = prefill_message
    return initial


def home(request):
    divisions = ServiceDivision.objects.filter(is_published=True).prefetch_related("offerings").order_by("sort_order")
    featured_projects = (
        PortfolioProject.objects.filter(is_published=True, is_featured=True)
        .order_by("sort_order", "title")[:6]
    )
    pricing_by_country = {
        iso: list(
            PricingTier.objects.filter(is_published=True, country_iso=iso)
            .order_by("-is_popular", "sort_order")[:3]
        )
        for iso in ("AE", "US", "IN")
    }
    insights = InsightArticle.objects.filter(is_published=True).order_by("-published_at")[:3]
    modal_form = ConsultationEnquiryForm(initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, "/"))
    return render(
        request,
        "marketing/home.html",
        {
            "page_title": "VMD | Global Full-Service Digital Agency — Strategy, Design, Engineering & Growth",
            "meta_description": (
                "VMD is an IIT-led global digital agency headquartered in India serving UAE, USA, and India across 6 divisions: "
                "Strategy, Creative, Digital, Technology, Growth & Managed Services."
            ),
            "divisions": divisions,
            "featured_projects": featured_projects,
            "pricing_by_country": pricing_by_country,
            "insights": insights,
            "consultation_form": modal_form,
            "country_snapshots": [COUNTRY_PAGE_DATA["uae"], COUNTRY_PAGE_DATA["usa"], COUNTRY_PAGE_DATA["india"]],
        },
    )


def about(request):
    divisions_count = ServiceDivision.objects.filter(is_published=True).count()
    return render(
        request,
        "marketing/about.html",
        {
            "page_title": "About VMD | IIT-Led Digital Agency & Engineering Ecosystem",
            "meta_description": (
                "Learn about VMD (Vedmata Web Designing, UDYAM-UP-71-0027077) — led by Divya Mohan Singh (IIT Madras) "
                "and Shreya Singh, serving UAE, USA, and India with transparent engineering."
            ),
            "divisions_count": divisions_count,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, "/about/")
            ),
        },
    )


def services_overview(request):
    divisions = ServiceDivision.objects.filter(is_published=True).prefetch_related("offerings").order_by("sort_order")
    return render(
        request,
        "marketing/services_overview.html",
        {
            "page_title": "Services & 6 Divisions | Strategy, Creative, Digital, Technology, Growth & Care — VMD",
            "meta_description": (
                "Explore VMD's six integrated service divisions plus Virtual Dedicated Resources and "
                "White-Label Agency Partnerships for UAE, USA, and India."
            ),
            "divisions": divisions,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, "/services/")
            ),
        },
    )


def division_detail(request, slug):
    division = get_object_or_404(ServiceDivision.objects.prefetch_related("offerings"), slug=slug, is_published=True)
    related_projects = (
        PortfolioProject.objects.filter(is_published=True, division_slug=division.slug)
        .order_by("sort_order")[:3]
    )
    all_divisions = ServiceDivision.objects.filter(is_published=True).order_by("sort_order")
    service_key = DIVISION_TO_SERVICE_KEY.get(division.slug, "digital")
    return render(
        request,
        "marketing/division_detail.html",
        {
            "page_title": f"{division.name} — {division.tagline} | VMD",
            "meta_description": division.short_summary[:155],
            "division": division,
            "offerings": division.offerings.all().order_by("sort_order"),
            "related_projects": related_projects,
            "all_divisions": all_divisions,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial(
                    "IN",
                    ConsultationEnquiry.BuyerTrack.GENERAL,
                    f"/services/{division.slug}/",
                    [service_key],
                )
            ),
        },
    )


def partnership_whitelabel_redirect(request):
    return redirect("white_label_partner", permanent=True)


def _has_spam_markers(text: str) -> bool:
    low = (text or "").lower()
    return any(m in low for m in ("<a ", "http://", "https://", "www.", "scam service", "***"))


@require_POST
def whitelabel_partner_submit(request):
    if not _check_rate_limit(request, "whitelabel_partner", limit=10, window=60):
        return JsonResponse({"ok": False, "error": "Too many requests. Please wait a minute and retry."}, status=429)
    if (request.POST.get("website_hp") or "").strip():
        return JsonResponse({"ok": True})  # Silent drop for bots
    full_name = (request.POST.get("full_name") or "").strip()
    company_name = (request.POST.get("company_name") or "").strip()
    phone = (request.POST.get("phone") or "").strip()
    email = (request.POST.get("email") or "").strip()
    notes = (request.POST.get("project_summary") or "").strip() or "White-Label Agency Partnership enquiry"
    if _has_spam_markers(f"{full_name} {company_name}"):
        return JsonResponse({"ok": False, "error": "Invalid characters or links in name/agency."}, status=400)
    if not full_name or not company_name or not phone or not email:
        return JsonResponse({"ok": False, "error": "Please fill in all required fields."}, status=400)
    ConsultationEnquiry.objects.create(
        full_name=full_name[:120],
        company_name=company_name[:140],
        email=email[:160],
        phone_number=phone[:32],
        country_interest="IN",
        country_dial_code="+91",
        buyer_track=ConsultationEnquiry.BuyerTrack.AGENCY_PARTNER,
        source_page=(request.POST.get("source_page") or "/white-label-partner/")[:200],
        message=notes[:1000],
    )
    return JsonResponse({"ok": True})


def partnership_whitelabel(request):
    region = request.GET.get("region", "uae").lower()
    iso = "US" if region == "usa" else "AE"
    return render(
        request,
        "marketing/partnership_whitelabel.html",
        {
            "page_title": "White Label Web Development Partner for Agencies | VMD",
            "meta_description": (
                "Grow your agency with VMD's white-label web development, SaaS, software, WhatsApp API, "
                "digital marketing and creative services. IITian-led technical delivery. Partner with us."
            ),
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial(
                    iso,
                    ConsultationEnquiry.BuyerTrack.AGENCY_PARTNER,
                    "/white-label-partner/",
                    ["white_label", "technology"],
                )
            ),
        },
    )


def partnership_whitelabel_hi(request):
    return render(
        request,
        "marketing/partnership_whitelabel_hi.html",
        {
            "page_title": "एजेंसियों के लिए व्हाइट लेबल वेब डेवलपमेंट पार्टनर | VMD",
            "meta_description": (
                "अपनी एजेंसी के ब्रांड नाम से वेबसाइट, सॉफ्टवेयर, SaaS, WhatsApp API और डिजिटल मार्केटिंग सेवाएं दें। "
                "IITian-led टेक्निकल टीम के साथ पार्टनरशिप करें।"
            ),
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial(
                    "IN",
                    ConsultationEnquiry.BuyerTrack.AGENCY_PARTNER,
                    "/hi/white-label-partner/",
                    ["white_label", "technology"],
                )
            ),
        },
    )


def dedicated_teams(request):
    tiers = PricingTier.objects.filter(
        is_published=True,
        category=PricingTier.Category.DEDICATED,
    ).order_by("country_iso", "sort_order")
    return render(
        request,
        "marketing/dedicated_teams.html",
        {
            "page_title": "Virtual Dedicated Designers, Developers & Teams | VMD",
            "meta_description": (
                "Hire a Virtual Dedicated Designer, Python/Django Developer, Marketing Specialist, or full "
                "Technology Pod integrated into structured sprint workflows."
            ),
            "dedicated_tiers": tiers,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial(
                    "US",
                    ConsultationEnquiry.BuyerTrack.DEDICATED_TEAM,
                    "/dedicated-teams/",
                    ["dedicated"],
                )
            ),
        },
    )


def solution_startups(request):
    startup_projects = PortfolioProject.objects.filter(
        is_published=True,
        division_slug__in=["technology", "digital"],
    ).order_by("sort_order")[:3]
    tiers = PricingTier.objects.filter(
        is_published=True,
        category=PricingTier.Category.SOFTWARE,
    ).order_by("country_iso", "sort_order")
    return render(
        request,
        "marketing/solution_startups.html",
        {
            "page_title": "Startup & SaaS MVP Engineering (Python/Django & APIs) | VMD",
            "meta_description": (
                "Launch production SaaS MVPs, mobile backends, and multi-tenant web applications with IIT-led "
                "Python/Django architecture and clean IP ownership."
            ),
            "startup_projects": startup_projects,
            "software_tiers": tiers,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial(
                    "US",
                    ConsultationEnquiry.BuyerTrack.STARTUP_FOUNDER,
                    "/solutions/startups/",
                    ["strategy", "technology"],
                )
            ),
        },
    )


def solution_sme(request):
    tiers = PricingTier.objects.filter(
        is_published=True,
        category__in=[
            PricingTier.Category.WEBSITE,
            PricingTier.Category.PRODUCT,
            PricingTier.Category.MANAGED,
        ],
    ).order_by("country_iso", "sort_order")
    sme_projects = PortfolioProject.objects.filter(
        is_published=True,
        record_type=PortfolioProject.RecordType.VERIFIED_LIVE,
    ).order_by("sort_order")[:4]
    return render(
        request,
        "marketing/solution_sme.html",
        {
            "page_title": "SME Digital Solutions, Websites, Custom ERP & EduCore OS | VMD",
            "meta_description": (
                "Modernize your SME with fast conversion websites, custom CRM/ERP automation, EduCore OS for schools, "
                "and ongoing managed hosting."
            ),
            "sme_tiers": tiers,
            "sme_projects": sme_projects,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial(
                    "IN",
                    ConsultationEnquiry.BuyerTrack.SME_OWNER,
                    "/solutions/sme/",
                    ["digital", "technology"],
                )
            ),
        },
    )


def industries(request):
    blueprints = PortfolioProject.objects.filter(
        is_published=True,
        record_type=PortfolioProject.RecordType.ENGINEERING_BLUEPRINT,
    ).order_by("sort_order")
    live_examples = PortfolioProject.objects.filter(
        is_published=True,
        record_type=PortfolioProject.RecordType.VERIFIED_LIVE,
    ).order_by("sort_order")[:4]
    return render(
        request,
        "marketing/industries.html",
        {
            "page_title": "Industries & Vertical Platforms (EduCore OS, CareFlow OS, Real Estate) | VMD",
            "meta_description": (
                "Explore VMD vertical digital architecture for Education (EduCore OS), Healthcare (CareFlow OS), "
                "Real Estate, E-Commerce, and Travel."
            ),
            "blueprints": blueprints,
            "live_examples": live_examples,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial(
                    "IN",
                    ConsultationEnquiry.BuyerTrack.EDUCORE_INSTITUTION,
                    "/industries/",
                    ["technology", "digital"],
                )
            ),
        },
    )


def country_landing(request, country_key):
    cfg = COUNTRY_PAGE_DATA.get(country_key)
    if not cfg:
        raise Http404("Country page not found")
    tiers = PricingTier.objects.filter(
        is_published=True,
        country_iso=cfg["iso"],
    ).order_by("sort_order")
    return render(
        request,
        "marketing/country_landing.html",
        {
            "page_title": cfg["title"],
            "meta_description": cfg["meta_description"],
            "country_cfg": cfg,
            "country_tiers": tiers,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial(
                    cfg["iso"],
                    cfg["buyer_track"],
                    f"/{country_key}/",
                    cfg["default_services"],
                )
            ),
        },
    )


def work_list(request):
    projects = PortfolioProject.objects.filter(is_published=True).order_by("sort_order", "title")
    record_types = PortfolioProject.RecordType.choices
    industries_list = sorted(set(projects.values_list("industry", flat=True)))
    return render(
        request,
        "marketing/work.html",
        {
            "page_title": "Work, Case Studies & Engineering Blueprints | VMD",
            "meta_description": (
                "Inspect verified live VMD client websites, anonymized case studies, and clearly labeled "
                "Engineering Blueprints including EduCore OS and CareFlow OS."
            ),
            "projects": projects,
            "record_types": record_types,
            "industries_list": industries_list,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, "/work/"),
                auto_id="modal_id_%s",
            ),
        },
    )


def case_study_detail(request, slug):
    project = get_object_or_404(PortfolioProject, slug=slug, is_published=True)
    related_projects = (
        PortfolioProject.objects.filter(is_published=True)
        .exclude(pk=project.pk)
        .order_by("sort_order")[:3]
    )
    return render(
        request,
        "marketing/case_study_detail.html",
        {
            "page_title": f"{project.title} — VMD Case Study & Architecture",
            "meta_description": project.summary[:155],
            "project": project,
            "related_projects": related_projects,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial(
                    project.country_iso if project.country_iso in {"AE", "US", "IN"} else "IN",
                    ConsultationEnquiry.BuyerTrack.GENERAL,
                    f"/work/{project.slug}/",
                )
            ),
        },
    )


def pricing(request):
    tiers_by_country = {
        iso: list(PricingTier.objects.filter(is_published=True, country_iso=iso).order_by("sort_order"))
        for iso in ("AE", "US", "IN")
    }
    requested_country = request.GET.get("country", "AE").upper()
    active_country = requested_country if requested_country in {"AE", "US", "IN"} else "AE"
    return render(
        request,
        "marketing/pricing.html",
        {
            "page_title": "Transparent International Pricing (AED / USD / INR) | VMD",
            "meta_description": (
                "Compare project, retainer, dedicated virtual resource, and white-label agency pricing "
                "across UAE (AED), USA (USD), and India (INR)."
            ),
            "tiers_by_country": tiers_by_country,
            "active_country": active_country,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial(active_country, ConsultationEnquiry.BuyerTrack.GENERAL, "/pricing/")
            ),
        },
    )


def insights_list(request):
    articles = InsightArticle.objects.filter(is_published=True).order_by("-published_at")
    return render(
        request,
        "marketing/insights_list.html",
        {
            "page_title": "Insights, Engineering Architecture & Growth Strategy | VMD",
            "meta_description": (
                "Practical insights from VMD on Django scalability, white-label agency operations, "
                "UAE/US conversion websites, and school/clinic automation."
            ),
            "articles": articles,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, "/insights/")
            ),
        },
    )


def insight_detail(request, slug):
    article = get_object_or_404(InsightArticle, slug=slug, is_published=True)
    other_articles = InsightArticle.objects.filter(is_published=True).exclude(pk=article.pk).order_by("-published_at")[:3]
    return render(
        request,
        "marketing/insight_detail.html",
        {
            "page_title": article.seo_title or f"{article.title} | VMD Insights",
            "meta_description": article.seo_description or article.excerpt[:155],
            "article": article,
            "other_articles": other_articles,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, f"/insights/{article.slug}/")
            ),
        },
    )


def _save_enquiry(request, form):
    with transaction.atomic():
        enquiry = form.save()
        SystemAuditLog.objects.create(
            actor=request.user if request.user.is_authenticated else None,
            action_type="LEAD_CREATED",
            target_model="ConsultationEnquiry",
            target_id=str(enquiry.id),
            summary=f"Inbound {enquiry.country_interest} lead ({enquiry.buyer_track}) from {enquiry.source_page or 'web'}",
            ip_address=request.META.get("REMOTE_ADDR"),
        )
    return enquiry


def contact_view(request):
    if request.method == "POST":
        if not _check_rate_limit(request, "contact", limit=25, window=60):
            messages.error(request, "Too many requests from your IP. Please wait a minute before trying again.")
            form = ConsultationEnquiryForm(request.POST)
        else:
            form = ConsultationEnquiryForm(request.POST)
            if form.is_valid():
                _save_enquiry(request, form)
                messages.success(
                    request,
                    "Thank you! Your inquiry has been logged and our engineering team will respond within 4 business hours.",
                )
                return redirect("thank_you")
            messages.error(request, "Please review the highlighted fields below and try again.")
    else:
        form = ConsultationEnquiryForm(
            initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, "/contact/")
        )

    return render(
        request,
        "marketing/contact.html",
        {
            "page_title": "Contact VMD | UAE, USA & India Digital Strategy & Engineering",
            "meta_description": (
                "Connect with VMD for websites, custom Django applications, EduCore OS, SEO growth, or "
                "white-label agency partnerships. Phone, WhatsApp & online consultation."
            ),
            "form": form,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, "/contact/"),
                auto_id="modal_id_%s",
            ),
        },
    )


def book_consultation(request):
    region = request.GET.get("region", "").lower()
    iso_map = {"uae": "AE", "ae": "AE", "usa": "US", "us": "US", "india": "IN", "in": "IN"}
    default_iso = iso_map.get(region, "IN")

    raw_track = request.GET.get("track", "").strip().lower()
    if raw_track in BUYER_TRACK_ALIASES:
        default_track = BUYER_TRACK_ALIASES[raw_track]
    elif raw_track.upper() in dict(ConsultationEnquiry.BuyerTrack.choices):
        default_track = raw_track.upper()
    else:
        default_track = ConsultationEnquiry.BuyerTrack.GENERAL

    tier_note = request.GET.get("tier", "").strip()
    prefill_msg = f"Interested in scope/package: {tier_note}" if tier_note else ""
    service_param = request.GET.get("service", "").strip().lower()
    valid_services = {k for k, _ in ConsultationEnquiry.SERVICE_CHOICES}
    default_services = [service_param] if service_param in valid_services else []

    if request.method == "POST":
        if not _check_rate_limit(request, "book_consultation", limit=25, window=60):
            messages.error(request, "Too many requests from your IP. Please wait a minute before trying again.")
            form = ConsultationEnquiryForm(request.POST)
        elif _has_spam_markers(f"{request.POST.get('full_name', '')} {request.POST.get('company_name', '')}"):
            messages.error(request, "Links or invalid characters are not allowed in name/company.")
            form = ConsultationEnquiryForm(request.POST)
        else:
            form = ConsultationEnquiryForm(request.POST)
            if form.is_valid():
                _save_enquiry(request, form)
                messages.success(request, "Consultation brief received! We will confirm your discovery slot shortly.")
                return redirect("thank_you")
            messages.error(request, "Please correct the highlighted fields to submit your consultation request.")
    else:
        form = ConsultationEnquiryForm(
            initial=_enquiry_initial(
                default_iso,
                default_track,
                "/book-consultation/",
                default_services=default_services,
                prefill_message=prefill_msg,
            )
        )

    return render(
        request,
        "marketing/book_consultation.html",
        {
            "page_title": "Book a Strategy Consultation | VMD Global Digital Agency",
            "meta_description": (
                "Schedule a 20-minute architecture, white-label partnership, or digital growth consultation "
                "aligned with UAE, USA, or India business hours."
            ),
            "form": form,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial(default_iso, default_track, "/book-consultation/"),
                auto_id="modal_id_%s",
            ),
        },
    )


@require_POST
def consultation_submit_api(request):
    """AJAX JSON submission endpoint for Split Consultation Modal with full validation & audit logging."""
    if not _check_rate_limit(request, "consultation_api", limit=25, window=60):
        return JsonResponse(
            {"success": False, "errors": {"__all__": ["Too many submissions. Please wait a minute and retry."]}},
            status=429,
        )
    if _has_spam_markers(f"{request.POST.get('full_name', '')} {request.POST.get('company_name', '')}"):
        return JsonResponse(
            {"success": False, "errors": {"__all__": ["Links or invalid characters are not allowed in name/company."]}},
            status=400,
        )
    form = ConsultationEnquiryForm(request.POST)
    if form.is_valid():
        enquiry = _save_enquiry(request, form)
        return JsonResponse(
            {
                "success": True,
                "enquiry_id": str(enquiry.id),
                "message": "Your brief has been received. Expect a personal response within 4 business hours.",
            },
            status=201,
        )
    return JsonResponse({"success": False, "errors": form.errors}, status=400)


def careers_view(request):
    if request.method == "POST":
        if not _check_rate_limit(request, "careers", limit=20, window=60):
            messages.error(request, "Too many submissions. Please wait a minute before retrying.")
            form = CareerApplicationForm(request.POST, request.FILES)
        else:
            form = CareerApplicationForm(request.POST, request.FILES)
            if form.is_valid():
                app = form.save()
                SystemAuditLog.objects.create(
                    action_type="CAREER_APPLICATION",
                    target_model="CareerApplication",
                    target_id=str(app.id),
                    summary=f"Role application ({app.role_applied}) submitted",
                    ip_address=request.META.get("REMOTE_ADDR"),
                )
                messages.success(
                    request,
                    "Application submitted! Our leadership team will review your profile and reach out.",
                )
                return redirect("thank_you")
            messages.error(request, "Please verify the form fields and resubmit.")
    else:
        form = CareerApplicationForm()

    from .models import JobOpening
    return render(
        request,
        "marketing/careers.html",
        {
            "page_title": "Careers & International Sales Partner Roles | VMD",
            "meta_description": (
                "Apply for Software Sales Executive, Python/Django engineering, UI/UX design, or SEO growth "
                "roles at VMD Online Services."
            ),
            "jobs": JobOpening.objects.filter(is_published=True),
            "form": form,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, "/careers/")
            ),
        },
    )


def thank_you_view(request):
    return render(
        request,
        "marketing/thank_you.html",
        {
            "page_title": "Thank You | VMD",
            "meta_description": "Thank you for contacting VMD. Your inquiry has been received.",
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, "/thank-you/")
            ),
        },
    )


def legal_view(request, doc_type):
    configs = {
        "privacy": {
            "title": "Privacy Policy | VMD (Vedmata Web Designing)",
            "meta": (
                "How VMD collects, stores, and safeguards inquiry and client project data across India, "
                "UAE, and USA engagements."
            ),
            "heading": "Privacy Policy",
            "doc_type": "privacy",
        },
        "terms": {
            "title": "Terms of Service | VMD (Vedmata Web Designing)",
            "meta": (
                "Terms governing website usage, project scoping, intellectual property transfer, and "
                "payment milestones at VMD."
            ),
            "heading": "Terms of Service",
            "doc_type": "terms",
        },
        "refund": {
            "title": "Refund & Cancellation Policy | VMD (Vedmata Web Designing)",
            "meta": "Transparent milestone cancellation, revision, and refund terms for VMD digital services.",
            "heading": "Refund & Cancellation Policy",
            "doc_type": "refund",
        },
    }
    cfg = configs.get(doc_type)
    if not cfg:
        raise Http404("Policy page not found")
    return render(
        request,
        "marketing/legal.html",
        {
            "page_title": cfg["title"],
            "meta_description": cfg["meta"],
            "legal_heading": cfg["heading"],
            "doc_type": cfg["doc_type"],
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, f"/{doc_type}/")
            ),
        },
    )


def founders_desk_view(request):
    return render(
        request,
        "marketing/founders_desk.html",
        {
            "page_title": "Founder's Desk — A Note from Divy Mohan Singh | VMD Online",
            "meta_description": (
                "Building technology with purpose. Creating value that lasts. "
                "Read the Founder's Note from Divy Mohan Singh, Founder & CEO of VMD Online."
            ),
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, "/founders-desk/")
            ),
        },
    )


def job_detail_view(request, slug):
    from django.db.models import F
    from .models import JobOpening
    job = get_object_or_404(JobOpening, slug=slug, is_published=True)
    if request.method == "GET":
        JobOpening.objects.filter(id=job.id).update(views_count=F("views_count") + 1)
        job.refresh_from_db(fields=["views_count"])
    if request.method == "POST":
        form = CareerApplicationForm(request.POST, request.FILES, min_age=job.min_age)
        if form.is_valid():
            app = form.save(commit=False)
            dept_l = (job.department or "").lower()
            if "sales" not in dept_l:
                if "design" in dept_l:
                    app.role_applied = "UI_UX_DESIGNER"
                elif "marketing" in dept_l or "seo" in dept_l or "growth" in dept_l:
                    app.role_applied = "GROWTH_SEO"
                else:
                    app.role_applied = "PYTHON_DJANGO_DEV"
            app.experience_summary = f"[Applied for: {job.title}] {app.experience_summary}".strip()
            app.save()
            messages.success(request, f"Application submitted for {job.title}! Our team will reach out shortly.")
            return redirect("thank_you")
        err_summary = "; ".join(f"{k}: {', '.join(v)}" for k, v in form.errors.items())
        messages.error(request, f"Please check the form fields ({err_summary}).")
    else:
        form = CareerApplicationForm(min_age=job.min_age)
    return render(
        request,
        "marketing/job_detail.html",
        {
            "job": job,
            "form": form,
            "og_image_url": request.build_absolute_uri(job.og_image.url) if job.og_image else "",
            "page_title": f"{job.title} ({job.work_mode}) — Careers | VMD Online",
            "meta_description": f"Apply for {job.title} ({job.work_mode}, {job.location}) at VMD Online. {job.salary_display}.",
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, f"/careers/{job.slug}/")
            ),
        },
    )


@require_GET
def career_check_duplicate_api(request):
    from .models import CareerApplication

    email = (request.GET.get("email") or "").strip()
    phone = (request.GET.get("phone") or "").strip()
    email_exists = False
    phone_exists = False
    if email and "@" in email:
        email_exists = CareerApplication.objects.filter(email__iexact=email).exists()
    if phone:
        digits = "".join(ch for ch in phone if ch.isdigit())
        if len(digits) >= 7:
            tail = digits[-10:] if len(digits) >= 10 else digits
            phone_exists = CareerApplication.objects.filter(phone_number__endswith=tail).exists()
    return JsonResponse({"email_exists": email_exists, "phone_exists": phone_exists})


def edtech_service_view(request):
    """Dedicated EdTech (VMD EducationOS) services & features page with Hinglish/English toggle."""
    return render(
        request,
        "marketing/service_edtech.html",
        {
            "page_title": "EdTech — VMD EducationOS | VMD Online",
            "meta_description": "Complete Digital Operating System for Schools, Coaching Institutes & Colleges with AI & WhatsApp Chatbot.",
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, "/services/edtech/")
            ),
        },
    )


def health_service_view(request):
    """Dedicated Health (VMD HealthOS) services & features page with Hinglish/English toggle."""
    return render(
        request,
        "marketing/service_health.html",
        {
            "page_title": "Health — VMD HealthOS | VMD Online",
            "meta_description": "Hospital Management Software, Website, Android/iOS Apps, WhatsApp Communication & LiveConnect AI.",
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, "/services/health/")
            ),
        },
    )


def realestate_service_view(request):
    """Dedicated Real Estate (VMD RealEstateOS) services & features page with Hinglish/English toggle."""
    return render(
        request,
        "marketing/service_realestate.html",
        {
            "page_title": "Real Estate — VMD RealEstateOS | VMD Online",
            "meta_description": "Complete Real Estate CRM, Inventory, Site Visits, Broker Portal & Golden WhatsApp AI Chatbot.",
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, "/services/realestate/")
            ),
        },
    )


def commerce_service_view(request):
    """Dedicated Commerce (VMD CommerceOS) services & features page with Hinglish/English toggle."""
    return render(
        request,
        "marketing/service_commerce.html",
        {
            "page_title": "Commerce — VMD CommerceOS | VMD Online",
            "meta_description": "Complete D2C E-Commerce Storefront, Inventory, Razorpay/UPI Checkout, Apps & Golden AI WhatsApp Chatbot.",
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, "/services/commerce/")
            ),
        },
    )


def guest_experience_service_view(request):
    """Dedicated VMD Guest Experience & Operations Suite page with 6 editions & Hinglish/English toggle."""
    return render(
        request,
        "marketing/service_guest_experience.html",
        {
            "page_title": "Guest Experience Suite — StayOS, DineOS, VenueOS, TravelOS | VMD Online",
            "meta_description": "Connected software ecosystem for stays, dining, venues, events, and travel experiences.",
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, "/services/guest-experience/")
            ),
        },
    )


def offer_onboarding_view(request, offer_id):
    """Employee post-offer acceptance & salary payout form."""
    from apps.core.models import SystemAuditLog
    from apps.workspace.models import EmployeePayoutDetail, OfferLetter

    offer = get_object_or_404(OfferLetter.objects.select_related("application"), id=offer_id)
    existing = getattr(offer, "payout_detail", None)
    candidate_name = offer.candidate_name or (offer.application.full_name if offer.application else "Candidate")
    if request.method == "POST" and not existing:
        mode = (request.POST.get("payout_mode") or "BANK").strip()
        holder = (request.POST.get("account_holder_name") or "").strip()
        acc_type = (request.POST.get("account_type") or "SAVINGS").strip()
        bank = (request.POST.get("bank_name") or "").strip()
        acc = (request.POST.get("account_number") or "").strip()
        acc_confirm = (request.POST.get("confirm_account_number") or "").strip()
        ifsc = (request.POST.get("ifsc_code") or "").strip().upper()
        upi = (request.POST.get("upi_id") or "").strip()
        country = (request.POST.get("residence_country") or "India").strip()
        pan = (request.POST.get("pan_number") or "").strip().upper()
        accepted = request.POST.get("accepted_terms") == "1"
        id_file = request.FILES.get("national_id_file")

        if not accepted:
            messages.error(request, "Please confirm that all information is correct and accept the Offer Letter.")
        elif mode == "UPI" and not upi:
            messages.error(request, "Please enter your UPI ID or UPI mobile number.")
        elif mode == "BANK" and (not holder or not bank or not acc or not ifsc or acc != acc_confirm):
            messages.error(request, "Please fill all bank details and ensure account numbers match.")
        else:
            EmployeePayoutDetail.objects.create(
                offer=offer,
                payout_mode=mode,
                account_holder_name=holder or candidate_name,
                account_type=acc_type,
                bank_name=bank,
                account_number=acc,
                ifsc_code=ifsc,
                upi_id=upi,
                residence_country=country,
                national_id_file=id_file,
                pan_number=pan,
                accepted_terms=True,
            )
            offer.status = OfferLetter.Status.ACCEPTED
            offer.save(update_fields=["status"])
            SystemAuditLog.objects.create(
                action_type="OFFER_ACCEPTED",
                target_model="OfferLetter",
                target_id=str(offer.id),
                summary=f"Offer accepted & {mode} payout submitted by {candidate_name}",
                ip_address=request.META.get("REMOTE_ADDR"),
            )
            messages.success(request, "Offer Letter accepted and salary details submitted! Welcome to VMD Online Solutions.")
            return redirect("offer_onboarding", offer_id=offer.id)

    return render(
        request,
        "marketing/offer_onboarding.html",
        {
            "page_title": "Accept Offer & Salary Details | VMD Online",
            "offer": offer,
            "candidate_name": candidate_name,
            "existing": existing,
            "consultation_form": ConsultationEnquiryForm(
                initial=_enquiry_initial("IN", ConsultationEnquiry.BuyerTrack.GENERAL, f"/onboarding/{offer.id}/")
            ),
        },
    )
