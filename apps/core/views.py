"""Core infrastructure views: health checks, robots.txt, dynamic sitemap, errors, and Workspace boundaries."""
from django.core.cache import cache
from django.db import connection
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone


def healthz(request):
    """Liveness check endpoint for load balancers."""
    return JsonResponse({"status": "ok", "service": "vmdonline"}, status=200)


def readyz(request):
    """Readiness check verifying DB and cache connectivity."""
    checks = {"database": False, "cache": False}
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        checks["database"] = True
    except Exception:
        checks["database"] = False

    try:
        cache.set("vmd:readyz", "1", timeout=5)
        checks["cache"] = cache.get("vmd:readyz") == "1"
    except Exception:
        checks["cache"] = False

    ok = all(checks.values())
    return JsonResponse({"status": "ready" if ok else "degraded", "checks": checks}, status=200 if ok else 503)


def robots_txt(request):
    """Robots directives protecting internal routes."""
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /malik/",
        "Disallow: /admin/",
        "Disallow: /workspace/",
        "Disallow: /portal/",
        "Disallow: /api/",
        "",
        f"Sitemap: https://vmdonline.in{reverse('sitemap_xml')}",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")


def sitemap_xml(request):
    """Dynamic XML sitemap listing all public VMD pages."""
    from apps.marketing.models import InsightArticle, PortfolioProject, ServiceDivision

    base = "https://vmdonline.in"
    today = timezone.now().date().isoformat()
    routes = [
        ("/", "weekly", "1.0"),
        ("/about/", "monthly", "0.8"),
        ("/services/", "weekly", "0.9"),
        ("/partnerships/white-label/", "weekly", "0.9"),
        ("/dedicated-teams/", "weekly", "0.9"),
        ("/solutions/startups/", "weekly", "0.9"),
        ("/solutions/sme/", "weekly", "0.9"),
        ("/industries/", "monthly", "0.8"),
        ("/uae/", "weekly", "0.9"),
        ("/usa/", "weekly", "0.9"),
        ("/india/", "weekly", "0.9"),
        ("/work/", "weekly", "0.9"),
        ("/case-studies/", "weekly", "0.8"),
        ("/pricing/", "weekly", "0.9"),
        ("/insights/", "weekly", "0.8"),
        ("/contact/", "monthly", "0.8"),
        ("/book-consultation/", "monthly", "0.9"),
        ("/careers/", "monthly", "0.6"),
        ("/privacy/", "yearly", "0.3"),
        ("/terms/", "yearly", "0.3"),
        ("/refund/", "yearly", "0.3"),
    ]
    entries = [(f"{base}{path}", today, freq, prio) for path, freq, prio in routes]

    for div in ServiceDivision.objects.filter(is_published=True):
        entries.append((f"{base}{reverse('division_detail', kwargs={'slug': div.slug})}", today, "monthly", "0.8"))
    for proj in PortfolioProject.objects.filter(is_published=True):
        entries.append((f"{base}{reverse('case_study_detail', kwargs={'slug': proj.slug})}", today, "monthly", "0.7"))
    for post in InsightArticle.objects.filter(is_published=True):
        entries.append((f"{base}{reverse('insight_detail', kwargs={'slug': post.slug})}", today, "monthly", "0.7"))

    parts = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod, changefreq, priority in entries:
        parts.append(
            f"  <url><loc>{loc}</loc><lastmod>{lastmod}</lastmod>"
            f"<changefreq>{changefreq}</changefreq><priority>{priority}</priority></url>"
        )
    parts.append("</urlset>")
    return HttpResponse("\n".join(parts), content_type="application/xml; charset=utf-8")


def workspace_gateway(request):
    """Explicitly isolated internal VMD Workspace boundary (Step 5 target)."""
    return render(
        request,
        "marketing/portal_boundary.html",
        {
            "boundary_title": "VMD Workspace",
            "boundary_badge": "Internal Agency Operating System • Step 5 Build",
            "boundary_desc": (
                "Strictly separated authenticated operations hub for country-wise CRM, "
                "multi-currency quotations, project milestones, timesheets, finance, and SLA support."
            ),
            "modules": [
                ("CRM & Country Pipelines", "UAE / USA / India lead routing, qualification & activity history"),
                ("Sales & Quotations", "VMDO/QUO generator with AED/USD/INR pricing, discounts & contracts"),
                ("Projects & Resources", "Milestones, Kanban tasks, 3-revision cap & utilization tracking"),
                ("Finance & Analytics", "Invoices, idempotent payment tracking, retainers & unit margins"),
            ],
            "page_title": "VMD Workspace | Internal Agency Operating System",
            "meta_description": "Authenticated boundary for VMD Workspace internal CRM, sales, project, and finance operations.",
        },
    )


def client_portal_gateway(request):
    """Explicitly isolated Client & White-Label Partner Portal boundary (Step 5 target)."""
    return render(
        request,
        "marketing/portal_boundary.html",
        {
            "boundary_title": "VMD Client & Partner Portal",
            "boundary_badge": "Tenant-Isolated Portal • Step 5 Build",
            "boundary_desc": (
                "Dedicated authenticated workspace where clients and NDA white-label agency partners "
                "inspect milestones, approve deliverables, download invoices, and manage SLA tickets."
            ),
            "modules": [
                ("Project Progress & Milestones", "Real-time sprint status and milestone approval sign-off"),
                ("Deliverables Vault", "Versioned staging links, files & structured 3-revision feedback"),
                ("Invoices & Receipts", "Multi-currency milestone invoices and verified payment ledger"),
                ("Priority Support Desk", "SLA-tracked support tickets with response timers"),
            ],
            "page_title": "VMD Client Portal | Deliverable & Milestone Access",
            "meta_description": "Dedicated client and white-label partner portal boundary for tracking live VMD projects.",
        },
    )


def error_401(request, exception=None):
    return render(request, "errors/401.html", status=401)


def error_403(request, exception=None):
    return render(request, "errors/403.html", status=403)


def error_404(request, exception=None):
    return render(request, "errors/404.html", status=404)


def error_500(request):
    return render(request, "errors/500.html", status=500)
