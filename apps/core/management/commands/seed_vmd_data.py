"""Idempotent seed command populating VMD BrandTheme, countries, 6 divisions, pricing tiers, verified work, blueprints, and insights."""
from datetime import date
from django.core.cache import cache
from django.core.management.base import BaseCommand
from django.db import transaction
from apps.core.models import BrandTheme, CountryConfig
from apps.marketing.models import (
    AvailabilityStatus,
    InsightArticle,
    PortfolioProject,
    PricingTier,
    ServiceDivision,
    ServiceOffering,
)


class Command(BaseCommand):
    help = "Idempotently seed VMD core theme, country configs, 6 service divisions, regional pricing, work, and insights."

    @transaction.atomic
    def handle(self, *args, **options):
        self._seed_theme()
        self._seed_countries()
        divisions_map = self._seed_divisions()
        self._seed_offerings(divisions_map)
        self._seed_pricing()
        self._seed_portfolio()
        self._seed_insights()
        cache.delete("vmd:active_theme:v1")
        cache.delete("vmd:country_configs:v1")
        cache.delete("vmd:divisions:v1")
        self.stdout.write(self.style.SUCCESS("Successfully seeded VMD data idempotently."))

    def _seed_theme(self):
        BrandTheme.objects.update_or_create(
            name="Executive Obsidian & Indigo",
            defaults={
                "is_active": True,
                "primary_hex": "#4F46E5",
                "primary_hover_hex": "#4338CA",
                "accent_hex": "#0D9488",
                "cta_warm_hex": "#F59E0B",
                "bg_canvas_hex": "#F8FAFC",
                "bg_dark_hex": "#0B1120",
                "heading_font": "Plus Jakarta Sans",
                "body_font": "Inter",
            },
        )
        # Optional secondary preset stored in DB for instant admin theme switching without touching CSS files.
        BrandTheme.objects.update_or_create(
            name="Emerald Sovereign",
            defaults={
                "is_active": False,
                "primary_hex": "#0F766E",
                "primary_hover_hex": "#115E59",
                "accent_hex": "#4F46E5",
                "cta_warm_hex": "#D97706",
                "bg_canvas_hex": "#F8FAFC",
                "bg_dark_hex": "#09151A",
                "heading_font": "Plus Jakarta Sans",
                "body_font": "Inter",
            },
        )

    def _seed_countries(self):
        countries = [
            {
                "iso_code": "AE",
                "name": "United Arab Emirates",
                "currency_code": "AED",
                "currency_symbol": "AED",
                "dial_code": "+971",
                "timezone_label": "GST (UTC+4)",
                "overlap_window": "Full daily working overlap (IST is +1.5h ahead of Dubai & Abu Dhabi)",
                "sort_order": 1,
                "is_active": True,
            },
            {
                "iso_code": "US",
                "name": "United States",
                "currency_code": "USD",
                "currency_symbol": "$",
                "dial_code": "+1",
                "timezone_label": "EST / CST / PST",
                "overlap_window": "Dedicated US morning overlap (8:30 AM – 1:30 PM EST) for standups & handoffs",
                "sort_order": 2,
                "is_active": True,
            },
            {
                "iso_code": "IN",
                "name": "India",
                "currency_code": "INR",
                "currency_symbol": "₹",
                "dial_code": "+91",
                "timezone_label": "IST (UTC+5:30)",
                "overlap_window": "Headquarters delivery from Lucknow & Sitapur, serving pan-India organizations",
                "sort_order": 3,
                "is_active": True,
            },
        ]
        for row in countries:
            iso = row.pop("iso_code")
            CountryConfig.objects.update_or_create(iso_code=iso, defaults=row)

    def _seed_divisions(self) -> dict[str, ServiceDivision]:
        data = [
            {
                "slug": "strategy",
                "code": "STRAT",
                "name": "VMD Strategy",
                "tagline": "Digital Audits, Market Positioning, Architecture Blueprints & Go-to-Market Planning",
                "short_summary": (
                    "Before a single template or line of backend code is written, VMD Strategy aligns commercial conversion funnels, "
                    "system architecture, database schemas, and milestone scopes so engineering budgets do not burn on guesswork."
                ),
                "problem_solved": (
                    "Founders and SMEs regularly lose months and capital building disjointed pages or oversized software without "
                    "clear buyer positioning, technical specifications, or measurable milestone acceptance criteria."
                ),
                "ideal_for": (
                    "SaaS founders scoping an MVP, multi-region SMEs planning digital transformation, and agencies needing pre-sales "
                    "technical estimation and architecture documentation."
                ),
                "deliverables": [
                    "UX, SEO & Technical Bottleneck Audit Report",
                    "Sitemap, Funnel Architecture & 7-Question Page Wireframe Spec",
                    "PostgreSQL Relational Schema, Role RBAC & API Boundary Blueprint",
                    "Fixed-Scope Milestone Roadmap & Cost-Controlled Build Estimate",
                ],
                "process_steps": [
                    {"step": "01", "title": "Commercial & UX Discovery", "detail": "Interview stakeholders, inspect competitors, and map buyer objections across UAE, USA, or India."},
                    {"step": "02", "title": "System & Funnel Blueprint", "detail": "Design conversion page flows, data models, auth boundaries, and third-party payment/WhatsApp integrations."},
                    {"step": "03", "title": "Scoped Milestone Proposal", "detail": "Deliver transparent week-by-week delivery checkpoints with clear acceptance criteria and pricing."},
                ],
                "faq_items": [
                    {"q": "Can we start with VMD Strategy before committing to full development?", "a": "Yes. Strategy blueprints stand alone with complete ownership of diagrams, wireframes, and schema specs, and we credit discovery toward full implementation if you proceed."},
                    {"q": "How quickly do agencies receive white-label technical estimates?", "a": "Standard agency scoping and effort breakdowns are returned within 24–48 business hours under strict NDA."},
                    {"q": "Do you cover compliance and payment gateway readiness in discovery?", "a": "Yes — we map Razorpay/UPI, Stripe, WhatsApp Business Cloud API, and RBAC permission requirements upfront."},
                ],
                "availability_status": AvailabilityStatus.AVAILABLE,
                "availability_note": "Delivered in-house by senior IIT-led engineering and conversion leads.",
                "icon_class": "bi-compass",
                "sort_order": 1,
            },
            {
                "slug": "creative",
                "code": "CREAT",
                "name": "VMD Creative",
                "tagline": "Brand Systems, UI/UX Product Interfaces, Packaging & Visual Communication",
                "short_summary": (
                    "Executive visual identity, responsive Figma UI/UX systems, product packaging, and clean digital collateral "
                    "designed to win trust with international enterprise and consumer buyers."
                ),
                "problem_solved": (
                    "Capable businesses lose high-ticket deals because outdated brochure websites, inconsistent color tokens, "
                    "and cluttered mobile layouts trigger immediate buyer skepticism."
                ),
                "ideal_for": (
                    "B2B firms upgrading brand credibility for UAE/US buyers, SaaS teams needing accessible component systems, "
                    "and agencies outsourcing high-craft UI/UX design."
                ),
                "deliverables": [
                    "Scalable SVG Logo Suite, Typography & Palette Token Architecture",
                    "Responsive Desktop (1440px) & Mobile (375px) UI/UX Design Systems",
                    "High-Converting Landing Page Visuals & Pitch Deck Presentation Templates",
                    "Brand Guidelines & Reusable Component Library (3 Structured Revision Rounds)",
                ],
                "process_steps": [
                    {"step": "01", "title": "Visual Positioning & Audit", "detail": "Benchmark category leaders and establish clean typography, contrast ratios, and buyer hierarchy."},
                    {"step": "02", "title": "Component & Token System", "detail": "Build reusable cards, navigation patterns, and accessibility-tested states (WCAG AA contrast)."},
                    {"step": "03", "title": "Handoff & Motion Spec", "detail": "Deliver production-ready SVG assets, CSS tokens, and GPU-safe micro-interaction guidelines."},
                ],
                "faq_items": [
                    {"q": "Do you deliver source vector and design tokens?", "a": "Yes. Brand kits include SVG marks, web-optimized PNG/WebP assets, typography pairing rules, and hex palettes."},
                    {"q": "How are specialized voice-over or studio video shoots handled?", "a": "Core UI/UX, brand systems, and web graphics are in-house; niche studio shoots and multi-language voice production are transparently partner-supported."},
                    {"q": "How many revision rounds are included?", "a": "Three structured revision rounds per milestone keep projects crisp and prevent endless feedback drift."},
                ],
                "availability_status": AvailabilityStatus.AVAILABLE,
                "availability_note": "UI/UX & Brand Systems in-house; specialized video shoots & studio dubbing partner-supported.",
                "icon_class": "bi-palette2",
                "sort_order": 2,
            },
            {
                "slug": "digital",
                "code": "DIGIT",
                "name": "VMD Digital",
                "tagline": "Conversion-Engineered Business Websites, Landing Pages & Custom E-Commerce",
                "short_summary": (
                    "Sub-second, mobile-first Django and responsive web platforms engineered with clean semantic HTML5, "
                    "accessible navigation, schema markup, and direct CRM/WhatsApp lead capture."
                ),
                "problem_solved": (
                    "Bloated page builders and patched templates load slowly on mobile, leak leads through broken forms, "
                    "suffer plugin vulnerabilities, and fail to answer what international buyers actually need to know."
                ),
                "ideal_for": (
                    "UAE, US, and Indian SMEs replacing sluggish sites, agencies commissioning clean responsive builds, "
                    "and product brands needing streamlined storefront checkout."
                ),
                "deliverables": [
                    "Mobile-First Custom Responsive Website (Zero Fragile Page Builders)",
                    "Clean Django / Dynamic CMS Admin for Content, Pricing & Portfolio Control",
                    "Multi-Region Lead Forms, Instant WhatsApp/Email Routing & Analytics Hooks",
                    "On-Page SEO Architecture, OpenGraph Metadata, Sitemap & Security Headers",
                ],
                "process_steps": [
                    {"step": "01", "title": "Conversion Copy & Wireframe", "detail": "Structure every core service section around the 7 buyer decision questions."},
                    {"step": "02", "title": "Frontend & Django Build", "detail": "Implement responsive grids, CSS tokens, accessible modals, and dynamic DB-backed sections."},
                    {"step": "03", "title": "Cross-Viewport QA & Launch", "detail": "Test 1440px, 768px, and 375px viewports, forms, TLS/HTTPS redirects, and Lighthouse performance."},
                ],
                "faq_items": [
                    {"q": "Why build websites with Django instead of generic WordPress plugins?", "a": "Clean HTML/CSS/Django removes plugin bloat, eliminates 3rd-party security patches every week, loads fast on mobile, and integrates cleanly into internal CRMs later."},
                    {"q": "Can we edit pricing, articles, and portfolio projects ourselves?", "a": "Yes — all core marketing entities live in structured database models editable through our secured admin dashboard."},
                    {"q": "Are WhatsApp buttons and international phone validation included?", "a": "Yes. Country dial-code selectors and international length validation work out of the box for UAE, USA, and India."},
                ],
                "availability_status": AvailabilityStatus.AVAILABLE,
                "availability_note": "Full in-house frontend + Django engineering.",
                "icon_class": "bi-globe2",
                "sort_order": 3,
            },
            {
                "slug": "technology",
                "code": "TECH",
                "name": "VMD Technology",
                "tagline": "Custom Python/Django SaaS, CRM, ERP, API Integrations & Vertical Platforms",
                "short_summary": (
                    "Production-grade web software built on Python/Django, PostgreSQL, Redis, and REST APIs — spanning "
                    "SaaS MVPs, bespoke business ERPs, client portals, EduCore OS for schools, and CareFlow OS for clinics."
                ),
                "problem_solved": (
                    "Growing teams hit a ceiling running operations across 12 disconnected spreadsheets and manual WhatsApp groups, "
                    "where missed follow-ups, billing errors, and lack of role permissions cost real revenue."
                ),
                "ideal_for": (
                    "Tech startups shipping investor-ready MVPs, agencies seeking white-label Django capacity, "
                    "and SMEs/schools/clinics automating multi-role workflows."
                ),
                "deliverables": [
                    "Modular Python/Django & PostgreSQL System Architecture with 100% IP Handover",
                    "Granular Role-Based Access Control (RBAC), Audit Logs & Tenant Isolation",
                    "Payment Gateway Integration (Razorpay / Stripe), Automated PDF Receipts & REST APIs",
                    "Automated Django Test Suite, Caching Resilience & Staging Environment",
                ],
                "process_steps": [
                    {"step": "01", "title": "Domain & Schema Modeling", "detail": "Define single-source-of-truth models, state transitions, and strict permission boundaries."},
                    {"step": "02", "title": "Weekly Sprint Delivery", "detail": "Ship working modules to staging every sprint with Git traceability and automated unit/integration tests."},
                    {"step": "03", "title": "Load Readiness & Handover", "detail": "Harden queries, configure backups, document APIs, and transition cleanly to production."},
                ],
                "faq_items": [
                    {"q": "Who owns the source code and intellectual property?", "a": "Upon milestone payment clearance, 100% of custom source code and repository IP belongs to you or your agency client."},
                    {"q": "Do you build mobile apps alongside Django web backends?", "a": "Yes — we architect unified REST API backends in Django paired with cross-platform Flutter or React Native mobile clients."},
                    {"q": "How do you prevent database or payment bugs in production?", "a": "Critical state mutations run inside database transactions (`transaction.atomic()`) with automated tests and structured audit logs."},
                ],
                "availability_status": AvailabilityStatus.AVAILABLE,
                "availability_note": "Core VMD engineering specialization led by IIT Madras leadership.",
                "icon_class": "bi-cpu",
                "sort_order": 4,
            },
            {
                "slug": "growth",
                "code": "GROWT",
                "name": "VMD Growth",
                "tagline": "Technical SEO, High-Intent Search Capture, Paid Funnels & Conversion Optimization",
                "short_summary": (
                    "Engineering-backed search visibility, clean schema markup, country-targeted landing pages, "
                    "and measurable lead funnel optimization built to compound qualified B2B and local demand."
                ),
                "problem_solved": (
                    "Even visually strong websites sit invisible on page five when technical SEO, crawl hygiene, "
                    "page-specific buyer copy, and lead-capture instrumentation are treated as an afterthought."
                ),
                "ideal_for": (
                    "Service businesses targeting commercial local or international keywords, SaaS brands building organic pipeline, "
                    "and agencies outsourcing structured technical SEO."
                ),
                "deliverables": [
                    "Technical SEO Remediation (Core Web Vitals, Sitemaps, Canonicals & Schema)",
                    "Multi-Country & Multi-Service Search Landing Architecture",
                    "Analytics, Conversion Event Tracking & Funnel Drop-Off Audits",
                    "Monthly Ranking, Traffic & Qualified Lead Attribution Reporting",
                ],
                "process_steps": [
                    {"step": "01", "title": "Technical & Intent Baseline", "detail": "Fix crawl errors, duplicate titles, speed bottlenecks, and map buyer-intent keyword clusters."},
                    {"step": "02", "title": "Content & Conversion Upgrade", "detail": "Launch service, industry, and regional landing pages engineered for clear action."},
                    {"step": "03", "title": "Iterative Funnel Tuning", "detail": "Track form conversion rates, refine CTAs, and grow high-authority content systematically."},
                ],
                "faq_items": [
                    {"q": "Do you guarantee arbitrary #1 rankings overnight?", "a": "No — we reject spammy backlink schemes and instead pair clean technical engineering, search intent architecture, and transparent monthly reporting."},
                    {"q": "Can VMD Growth optimize an existing site we didn't build?", "a": "Yes. We start with a technical audit and either remediate your live stack or propose a focused conversion rebuild where needed."},
                    {"q": "Do you run regional paid campaigns alongside SEO?", "a": "Yes, for qualified lead-gen funnels when unit economics and landing page tracking are verified first."},
                ],
                "availability_status": AvailabilityStatus.AVAILABLE,
                "availability_note": "Technical SEO & CRO in-house; large enterprise media buys scaled collaboratively.",
                "icon_class": "bi-graph-up-arrow",
                "sort_order": 5,
            },
            {
                "slug": "managed-services",
                "code": "MANAG",
                "name": "VMD Managed Services",
                "tagline": "Dedicated Cloud Hosting, Security Hardening, Automated Backups & SLA Care",
                "short_summary": (
                    "Sleep soundly after launch with ongoing Nginx/Gunicorn/PostgreSQL server administration, "
                    "automated daily encrypted backups, TLS renewal, uptime monitoring, and priority feature retainers."
                ),
                "problem_solved": (
                    "Agencies and businesses frequently watch newly launched platforms degrade within 6 months because "
                    "no engineer owns OS updates, backup verification, SSL checks, or small iterative enhancements."
                ),
                "ideal_for": (
                    "Organizations operating mission-critical portals, agencies bundling recurring maintenance retainers for clients, "
                    "and schools/SMEs without full-time DevOps staff."
                ),
                "deliverables": [
                    "Production Linux/VPS Provisioning (Nginx, Gunicorn, PostgreSQL, Redis, HTTPS)",
                    "Automated Daily Encrypted Database Backups & Verified Restore Drills",
                    "Dependency Security Patching, Firewall Hardening & Uptime Alerts",
                    "Monthly Engineering Enhancement Hours & Priority SLA Support Desk",
                ],
                "process_steps": [
                    {"step": "01", "title": "Infrastructure & Security Audit", "detail": "Inspect TLS, headers, database backups, environment secrets, and error monitoring."},
                    {"step": "02", "title": "Hardening & Backup Automation", "detail": "Configure off-site backup retention, health checks (`/healthz/`), and log rotation."},
                    {"step": "03", "title": "Ongoing SLA Stewardship", "detail": "Provide predictable monthly patching, uptime checks, and rapid engineering fixes."},
                ],
                "faq_items": [
                    {"q": "Can we stay on our own AWS, DigitalOcean, or Contabo server?", "a": "Yes — VMD manages your existing cloud/VPS account directly with full root ownership retained by your organization."},
                    {"q": "How quickly do critical incident tickets get acknowledged?", "a": "Managed Care retainers include priority SLA acknowledgment and pre-agreed recovery procedures."},
                    {"q": "Do retainers include small UI or feature updates?", "a": "Yes. Growth and Care retainers reserve monthly engineering hours for iterative content updates, new landing sections, and optimizations."},
                ],
                "availability_status": AvailabilityStatus.AVAILABLE,
                "availability_note": "Managed engineering care across VPS, cloud containers, and PostgreSQL stacks.",
                "icon_class": "bi-shield-check",
                "sort_order": 6,
            },
        ]

        divisions = {}
        for item in data:
            slug = item.pop("slug")
            obj, _ = ServiceDivision.objects.update_or_create(slug=slug, defaults=item)
            divisions[slug] = obj
        return divisions

    def _seed_offerings(self, divisions: dict[str, ServiceDivision]):
        offerings = [
            ("strategy", "digital-conversion-audit", "Conversion, UX & Technical Architecture Audit", "Full forensic review of messaging clarity, mobile friction, Core Web Vitals, and database architecture.", ["Audit scorecard", "Prioritized remediation roadmap"], AvailabilityStatus.AVAILABLE, True, 1),
            ("strategy", "saas-mvp-architecture-blueprint", "SaaS MVP Scope & Schema Blueprint", "Relational ERD, RBAC roles, third-party API plan, and phased build estimate.", ["ERD & state diagrams", "Fixed-milestone estimate"], AvailabilityStatus.AVAILABLE, True, 2),
            ("creative", "executive-brand-identity-kit", "Executive Brand Identity & Design System", "Clean SVG logo system, accessible typography/color tokens, and brand documentation.", ["Vector SVG mark suite", "Brand token guidelines"], AvailabilityStatus.AVAILABLE, True, 1),
            ("creative", "ui-ux-product-prototyping", "Web & SaaS UI/UX Design Systems", "Responsive Figma screens covering desktop 1440px, tablet 768px, and mobile 375px viewports.", ["Interactive component library", "3 revision cycles"], AvailabilityStatus.AVAILABLE, False, 2),
            ("creative", "studio-video-voice-production", "Multi-Language Voice & Commercial Video", "Studio dubbing and commercial motion shoots for campaigns.", ["Script storyboard", "Final master exports"], AvailabilityStatus.PARTNER_STAGED, False, 3),
            ("digital", "conversion-business-website", "Custom Django Business Website", "Sub-second responsive website tailored to convert international & regional traffic.", ["Custom templates", "Admin CMS & inquiry routing"], AvailabilityStatus.AVAILABLE, True, 1),
            ("digital", "high-intent-campaign-landing", "Campaign & Country Funnel Landing Pages", "Laser-focused conversion pages structured for Google/Meta ads and outbound sales.", ["Speed-tuned page", "Tracking & WhatsApp CTA"], AvailabilityStatus.AVAILABLE, True, 2),
            ("technology", "custom-django-saas-mvp", "Custom SaaS MVP & Web Application", "Multi-tenant Python/Django + PostgreSQL product engineering with clean auth and payments.", ["API & RBAC backend", "Automated test suite"], AvailabilityStatus.AVAILABLE, True, 1),
            ("technology", "custom-crm-erp-automation", "Bespoke Business CRM, ERP & Internal Portals", "Custom role-based portals replacing error-prone spreadsheet operations.", ["Custom workflow engine", "PDF quotes & invoices"], AvailabilityStatus.AVAILABLE, False, 2),
            ("technology", "educore-os-deployment", "EduCore OS — School & Coaching Suite", "Unified website, online admission, fee ledger, parent portal, and attendance alerts.", ["Branded public site", "Role portals & receipts"], AvailabilityStatus.AVAILABLE, True, 3),
            ("growth", "technical-seo-foundation", "Technical SEO & Schema Engineering", "Structured metadata, canonicalization, clean URLs, sitemaps, and search speed fixes.", ["Schema & sitemap setup", "Search Console diagnostics"], AvailabilityStatus.AVAILABLE, True, 1),
            ("growth", "cro-funnel-optimization", "Conversion Rate Optimization (CRO)", "Systematically improving CTA placement, form completion, and buyer clarity.", ["Drop-off review", "A/B ready landing iterations"], AvailabilityStatus.AVAILABLE, False, 2),
            ("managed-services", "vps-cloud-stewardship", "Managed VPS, Backups & Security Care", "Nginx/Gunicorn/PostgreSQL stewardship, encrypted daily backups, TLS, and uptime monitoring.", ["Daily verified backups", "Priority SLA response"], AvailabilityStatus.AVAILABLE, True, 1),
            ("managed-services", "white-label-care-retainer", "Agency Post-Launch Care Retainer", "Confidential ongoing bug fixes, updates, and server monitoring under your agency brand.", ["Monthly dev hours", "Zero end-client visibility"], AvailabilityStatus.AVAILABLE, True, 2),
        ]
        for div_slug, slug, title, summary, deliverables, avail, productized, order in offerings:
            ServiceOffering.objects.update_or_create(
                slug=slug,
                defaults={
                    "division": divisions[div_slug],
                    "title": title,
                    "summary": summary,
                    "deliverables": deliverables,
                    "availability_status": avail,
                    "is_productized": productized,
                    "sort_order": order,
                },
            )

    def _seed_pricing(self):
        tiers = [
            # UAE (AED)
            ("AE", PricingTier.Category.WEBSITE, "Corporate Conversion Website", "UAE SMEs, real estate & consultancies", "AED", "AED 6,500", "Starting Milestone Package", ["Custom mobile-first UI (up to 8 pages)", "Django dynamic CMS & inquiry routing", "WhatsApp Business & AED quote inquiry flow", "Technical SEO schema & sub-2s tuning", "1 month managed post-launch support"], True, 1),
            ("AE", PricingTier.Category.DEDICATED, "White-Label Agency Pod (Monthly)", "Confidential delivery under your Dubai agency NDA", "AED", "AED 8,500", "Per Month (Flexible Capacity)", ["Dedicated Python/Django + UI/UX pod capacity", "24–48h white-label technical scoping", "100% confidential Slack/Git/PM delivery", "Zero direct end-client exposure"], True, 2),
            ("AE", PricingTier.Category.SOFTWARE, "Custom CRM / SaaS MVP Build", "UAE startups & operations-heavy businesses", "AED", "AED 18,500", "Starting Phased Build", ["PostgreSQL relational architecture & RBAC", "Custom workflow dashboard, PDF invoices & APIs", "Payment gateway & notification hooks", "100% IP transfer & automated tests"], False, 3),
            ("AE", PricingTier.Category.GROWTH, "UAE Technical SEO & Growth", "Steady high-intent Dubai/Abu Dhabi search leads", "AED", "AED 3,200", "Per Month (3-Month Sprint)", ["On-page & structured schema engineering", "Targeted service & bilingual-ready landing pages", "Conversion telemetry & monthly lead review"], False, 4),
            # USA (USD)
            ("US", PricingTier.Category.WEBSITE, "Conversion Web Platform", "US B2B firms, consultancies & studios", "USD", "$2,400", "Starting Fixed Scope", ["Bespoke Figma design & clean responsive build", "Django CMS for dynamic offers & case studies", "Technical SEO, accessibility AA & security headers", "Direct CRM/HubSpot/webhook capture"], False, 1),
            ("US", PricingTier.Category.DEDICATED, "Dedicated Senior Django / Full-Stack", "US software teams & digital agencies (US morning overlap)", "USD", "$2,800", "Per Month (160 Hrs / FT)", ["100% allocated IIT-trained engineering talent", "US East/Central morning overlap for standups", "White-label ready with full IP & NDA protection", "Clean PR reviews, Django tests & CI hygiene"], True, 2),
            ("US", PricingTier.Category.SOFTWARE, "SaaS MVP Architecture & Launch", "Seed startups replacing no-code bottlenecks", "USD", "$5,500", "Starting 6-Week Build", ["Production auth, multi-tenant RBAC & Stripe billing", "Clean REST APIs, Redis cache & Postgres migrations", "Staging pipeline & automated test suite", "Full source code ownership upon milestone sign-off"], True, 3),
            ("US", PricingTier.Category.MANAGED, "US Production Care & SLA Retainer", "Ongoing infrastructure & iterative feature care", "USD", "$650", "Per Month", ["Automated daily encrypted PostgreSQL backups", "Security updates, TLS & uptime monitoring", "Dedicated monthly engineering & UI hours"], False, 4),
            # India (INR)
            ("IN", PricingTier.Category.WEBSITE, "Growth Business Website", "Indian SMEs, professionals & local leaders", "INR", "₹24,999", "Starting Fixed Milestone", ["Custom responsive site (no brittle templates)", "Dynamic Django Admin + Blog/Portfolio CMS", "WhatsApp lead routing & Razorpay readiness", "On-page SEO & 1-month launch support"], True, 1),
            ("IN", PricingTier.Category.PRODUCT, "EduCore OS — School & Coaching Suite", "Schools, academies & coaching institutes across India", "INR", "₹45,000", "Setup + Annual Support Option", ["Branded institute site + unified student record", "Online admission pipeline & fee receipts", "Parent/Student portal & attendance notifications", "Role-based Principal, Admin & Faculty dashboards"], True, 2),
            ("IN", PricingTier.Category.SOFTWARE, "Custom ERP / CRM & Startup MVP", "Growing enterprises & Indian tech founders", "INR", "₹75,000", "Starting Phased Engineering", ["Bespoke Django/PostgreSQL workflow system", "Role permissions, Excel import/export & PDF docs", "Razorpay/UPI webhook & REST API integrations", "Automated unit tests & full code ownership"], False, 3),
            ("IN", PricingTier.Category.MANAGED, "Managed VPS & Security Care", "Indian SMEs keeping mission-critical sites fast", "INR", "₹6,500", "Per Month", ["Nginx/Gunicorn/PostgreSQL tuning & SSL", "Daily off-site encrypted database backups", "Up to 8 hours/month updates & bug fixes"], False, 4),
        ]
        for iso, cat, name, subtitle, curr, price, cycle, features, popular, order in tiers:
            PricingTier.objects.update_or_create(
                country_iso=iso,
                category=cat,
                tier_name=name,
                defaults={
                    "subtitle": subtitle,
                    "currency_code": curr,
                    "price_display": price,
                    "billing_cycle": cycle,
                    "features": features,
                    "is_popular": popular,
                    "sort_order": order,
                    "is_published": True,
                },
            )

    def _seed_portfolio(self):
        projects = [
            {
                "slug": "youthcell-up-portal",
                "title": "Youthcell UP — Civic & Youth Outreach Web Platform",
                "client_or_label": "Youthcell UP (Verified Live Client)",
                "live_url": "https://uppyp.in/",
                "country_iso": "IN",
                "division_slug": "digital",
                "industry": "Civic & Youth Organization",
                "record_type": PortfolioProject.RecordType.VERIFIED_LIVE,
                "summary": "Public digital platform enabling structured regional youth outreach, announcements, and accessible member registration across Uttar Pradesh.",
                "problem": "Field coordination and statewide event announcements relied on scattered messaging forwards without an authoritative central web presence.",
                "solution": "Designed and shipped a fast mobile-first public website optimized for low-bandwidth regional smartphones and simple information hierarchy.",
                "deliverables": ["Responsive public portal", "Clear civic program navigation", "Mobile-first registration/contact paths", "Production hosting configuration"],
                "stack": ["HTML5", "Bootstrap 5", "Responsive CSS", "Python/Web Hosting"],
                "outcome_note": "Live production website actively serving public outreach at uppyp.in.",
                "is_featured": True,
                "sort_order": 1,
            },
            {
                "slug": "neem-karoli-travellers-platform",
                "title": "Neem Karoli Travellers — Pilgrimage & Regional Travel Portal",
                "client_or_label": "Neem Karoli Travellers (Verified Live Client)",
                "live_url": "https://neemkarolitravellers.com/",
                "country_iso": "IN",
                "division_slug": "digital",
                "industry": "Travel & Hospitality",
                "record_type": PortfolioProject.RecordType.VERIFIED_LIVE,
                "summary": "Conversion-oriented travel & cab booking showcase engineered for travelers planning Dham and Uttarakhand regional circuits.",
                "problem": "Prospective travelers needed transparent route itineraries, trustworthy operator branding, and frictionless instant trip inquiry on mobile.",
                "solution": "Built an intuitive itinerary showcase with mobile click-to-call/WhatsApp inquiry triggers and clear route categorization.",
                "deliverables": ["Custom travel showcase UI", "Itinerary & package structure", "Instant mobile inquiry triggers", "On-page search structure"],
                "stack": ["Django / Responsive Web", "Bootstrap", "SEO Metadata", "WhatsApp CTA"],
                "outcome_note": "Live production booking-intent site accessible at neemkarolitravellers.com.",
                "is_featured": True,
                "sort_order": 2,
            },
            {
                "slug": "swasti-naturals-brand-storefront",
                "title": "Swasti Naturals — D2C Consumer Brand & Catalog Presence",
                "client_or_label": "Swasti Naturals (Verified Live Client)",
                "live_url": "https://swastinaturals.com/",
                "country_iso": "IN",
                "division_slug": "digital",
                "industry": "Consumer Brands & Wellness",
                "record_type": PortfolioProject.RecordType.VERIFIED_LIVE,
                "summary": "Clean product catalog and brand storytelling platform presenting natural wellness offerings with clear trust cues and product inquiry flows.",
                "problem": "Consumer wellness buyers evaluate ingredient transparency and brand polish within seconds before trusting a D2C label.",
                "solution": "Crafted a visual product catalog balancing clean organic hierarchy, legible product descriptions, and responsive storefront navigation.",
                "deliverables": ["Brand visual polish", "Structured product catalog layout", "Mobile-first responsive design", "Direct customer inquiry channels"],
                "stack": ["Responsive UI", "Catalog Architecture", "Technical SEO", "Cloud Hosting"],
                "outcome_note": "Live verified storefront running at swastinaturals.com.",
                "is_featured": True,
                "sort_order": 3,
            },
            {
                "slug": "mukti-foundation-social-platform",
                "title": "Mukti Foundation — Non-Profit Impact & Outreach Portal",
                "client_or_label": "Mukti Foundation (Verified Live Client)",
                "live_url": "https://muktifoundation.co/",
                "country_iso": "IN",
                "division_slug": "digital",
                "industry": "Non-Profit & Social Impact",
                "record_type": PortfolioProject.RecordType.VERIFIED_LIVE,
                "summary": "Accessible public portal articulating social welfare initiatives, community programs, and transparent supporter connection.",
                "problem": "Community supporters and donors required a credible central portal detailing real initiatives clearly across desktop and mobile.",
                "solution": "Structured clean mission storytelling, accessible typography, and fast-loading community program pages.",
                "deliverables": ["Mission & impact web architecture", "Accessible semantic HTML layout", "Fast-loading campaign pages", "Production deployment"],
                "stack": ["HTML5/CSS3", "Responsive Grid", "SEO Basics", "Managed SSL"],
                "outcome_note": "Live public website operating at muktifoundation.co.",
                "is_featured": True,
                "sort_order": 4,
            },
            {
                "slug": "foundrfuse-startup-platform",
                "title": "Cross-Platform Startup Founder-Matching Application (Anonymized)",
                "client_or_label": "Verified Client Contract Delivery (Anonymized)",
                "live_url": "",
                "country_iso": "IN",
                "division_slug": "technology",
                "industry": "SaaS & Startup Platforms",
                "record_type": PortfolioProject.RecordType.ANONYMIZED_CASE,
                "summary": "Milestone-delivered Android & iOS mobile platform architecture scoped under formal VMD contract for founder discovery, verified onboarding, and matching workflows.",
                "problem": "Early-stage startup required coordinated mobile UX across iOS and Android with structured user verification and clear milestone IP protection.",
                "solution": "Delivered phased Flutter/API architecture backed by formal scoping agreements, 50/50 & milestone verification checkpoints, and clean IP transfer.",
                "deliverables": ["Cross-platform mobile modules", "API-backed onboarding & profile flows", "Formal milestone QA documentation", "Clean codebase handover"],
                "stack": ["Flutter", "Python / REST API", "Structured DB", "Milestone QA"],
                "outcome_note": "Client identity kept confidential per standard confidentiality practice until written showcase approval.",
                "is_featured": True,
                "sort_order": 5,
            },
            {
                "slug": "editorial-publishing-cms-platform",
                "title": "Dynamic Editorial Services & Blog CMS Platform (Anonymized)",
                "client_or_label": "Verified Client Contract Delivery (Anonymized)",
                "live_url": "",
                "country_iso": "IN",
                "division_slug": "digital",
                "industry": "Professional & Editorial Services",
                "record_type": PortfolioProject.RecordType.ANONYMIZED_CASE,
                "summary": "Dynamic Django + PostgreSQL + Cloud CDN editorial platform enabling independent article publishing, inquiry capture, and VPS deployment.",
                "problem": "Service owner needed to transition off static pages to an owned dynamic CMS capable of fast SEO publishing and structured lead capture.",
                "solution": "Engineered a modular Django + PostgreSQL CMS deployed on hardened VPS with CDN caching and 3 structured revision checkpoints.",
                "deliverables": ["Dynamic Django + PostgreSQL backend", "Cloud CDN + VPS deployment", "Self-managed Blog CMS", "1-month post-launch care"],
                "stack": ["Python / Django", "PostgreSQL", "Cloud CDN", "Linux VPS"],
                "outcome_note": "Delivered on schedule under formal milestone agreement; client brand anonymized cleanly.",
                "is_featured": False,
                "sort_order": 6,
            },
            {
                "slug": "educore-os-blueprint",
                "title": "EduCore OS — School Website, Admissions, Fee Ledger & Parent Portal",
                "client_or_label": "VMD Engineering Blueprint (Demo System)",
                "live_url": "",
                "country_iso": "IN",
                "division_slug": "technology",
                "industry": "Education & EdTech",
                "record_type": PortfolioProject.RecordType.ENGINEERING_BLUEPRINT,
                "summary": "Productized VMD reference architecture unifying a school's public website CMS with one single source of truth for online admissions, fee ledgers, attendance alerts, and parent/student RBAC portals.",
                "problem": "Schools and coaching institutes suffer disconnected website vendors, manual fee registers, WhatsApp chaos, and zero unified student history.",
                "solution": "Engineered a multi-role Django architecture linking public admissions forms directly to student records, digital receipt generation, and parent portal access.",
                "deliverables": ["Role-based Principal/Admin/Parent blueprint", "Fee ledger & receipt audit flow", "Online admissions-to-student promotion flow", "Public CMS integration pattern"],
                "stack": ["Django", "PostgreSQL", "RBAC Auth", "Razorpay / PDF"],
                "outcome_note": "Clearly labeled VMD Engineering Blueprint available for immediate institutional deployment & customization.",
                "is_featured": True,
                "sort_order": 7,
            },
            {
                "slug": "careflow-os-blueprint",
                "title": "CareFlow OS — Clinic & OPD Scheduling, EHR & Billing Architecture",
                "client_or_label": "VMD Engineering Blueprint (Demo System)",
                "live_url": "",
                "country_iso": "AE",
                "division_slug": "technology",
                "industry": "Healthcare & Clinics",
                "record_type": PortfolioProject.RecordType.ENGINEERING_BLUEPRINT,
                "summary": "Modular clinical workflow architecture covering patient appointment slots, OPD triage queue, doctor consultation notes, lab/pharmacy orders, and billing.",
                "problem": "Independent clinics struggle with front-desk queue bottlenecks, paper prescriptions, and missed follow-ups across UAE and Indian practices.",
                "solution": "Architected role-isolated reception, doctor, lab, and billing views inside Django with strict audit logging and WhatsApp appointment reminder hooks.",
                "deliverables": ["OPD Queue & Slot State Machine", "Audit-logged patient record structure", "Invoice & receipt ledger design", "Multi-branch isolation pattern"],
                "stack": ["Django", "PostgreSQL", "Audit Logging", "REST APIs"],
                "outcome_note": "Clearly labeled VMD Engineering Blueprint ready to customize for private clinics and polyclinics.",
                "is_featured": False,
                "sort_order": 8,
            },
            {
                "slug": "real-estate-conversion-blueprint",
                "title": "Executive Property & Advisory Showcase Architecture",
                "client_or_label": "VMD Engineering Blueprint (Demo Concept)",
                "live_url": "",
                "country_iso": "AE",
                "division_slug": "creative",
                "industry": "Real Estate & Advisory",
                "record_type": PortfolioProject.RecordType.ENGINEERING_BLUEPRINT,
                "summary": "Sub-second interactive property & luxury advisory template designed to eliminate sluggish sliders, dark-contrast failures, and hidden lead forms.",
                "problem": "Real estate and corporate portals frequently load heavy scripts and hide pricing/contact details behind multi-step walls.",
                "solution": "Demonstrates high-contrast editorial typography, interactive unit/budget filtering, WhatsApp instant callback drawers, and clean schema markup.",
                "deliverables": ["Obsidian & Porcelain design tokens", "Interactive unit/location filter UI", "Accessible mobile contact drawer", "Zero-bloat CSS/Vanilla JS architecture"],
                "stack": ["Semantic HTML5", "CSS Tokens", "Vanilla ES JS", "Bootstrap 5"],
                "outcome_note": "Clearly labeled VMD Engineering Blueprint illustrating UI standards exceeding competing templates.",
                "is_featured": False,
                "sort_order": 9,
            },
        ]
        for p in projects:
            slug = p.pop("slug")
            PortfolioProject.objects.update_or_create(slug=slug, defaults={**p, "is_published": True})

    def _seed_insights(self):
        articles = [
            {
                "slug": "why-serious-smes-outgrow-wordpress-for-django",
                "title": "Why Serious SMEs Outgrow Fragmented Website Templates and Choose Django",
                "category": "Engineering Architecture",
                "target_country": "GLOBAL",
                "excerpt": "How replacing brittle third-party plugin chains with a clean Python/Django modular platform eliminates security firefighting and connects marketing directly to business operations.",
                "read_minutes": 5,
                "author_name": "Divya Mohan Singh",
                "author_role": "Founder & Lead Engineer (IIT Madras)",
                "published_at": date(2026, 11, 15),
                "sections": [
                    {
                        "heading": "The Hidden Tax of Plugin Sprawl",
                        "body": "Most business websites start cheaply on a pre-built builder with 18 unrelated plugins handling forms, SEO, sliders, and caching. Within months, updates conflict, mobile load time creeps past 5 seconds, and marketing data remains trapped away from sales spreadsheets."
                    },
                    {
                        "heading": "One Modular Architecture from Public Funnel to CRM",
                        "body": "When VMD builds in Python/Django, every inquiry captures directly into a relational PostgreSQL database with audit trails, validation, and role permissions. As your company grows, the same clean core expands into client portals, automated PDF quotes, and invoicing — without throwing away your website."
                    },
                    {
                        "heading": "Predictable Performance and Ownership",
                        "body": "Clean semantic HTML, GPU-safe CSS transitions, strict security headers, and zero unnecessary client-side bundles regularly outperform commercial templates by wide margins on Core Web Vitals and security audits."
                    },
                ],
                "seo_title": "Django Modular Platforms vs Brittle Website Templates | VMD Insights",
                "seo_description": "Engineering comparison explaining why growing SMEs and funded startups transition to modular Django + PostgreSQL platforms.",
            },
            {
                "slug": "white-label-engineering-pods-uae-usa-agencies",
                "title": "Structuring High-Margin White-Label Delivery for UAE & US Digital Agencies",
                "category": "Agency Partnerships",
                "target_country": "AE / US",
                "excerpt": "Practical operational guardrails — NDA isolation, 48-hour technical scoping, Git workflow hygiene, and timezone overlap — that protect agency reputation.",
                "read_minutes": 6,
                "author_name": "Divya Mohan Singh",
                "author_role": "Founder & Lead Engineer",
                "published_at": date(2026, 11, 22),
                "sections": [
                    {
                        "heading": "Why Generic Freelancer Sourcing Fails Agencies",
                        "body": "Digital and branding agencies in Dubai and the US lose margin not because they lack client demand, but because ad-hoc contractors miss deadlines, communicate unprofessionally, or build undocumented code that collapses during client QA."
                    },
                    {
                        "heading": "VMD's Confidential White-Label Protocol",
                        "body": "Under a formal mutual NDA, VMD engineers never appear on end-client channels. Your account lead receives realistic 48-hour milestone estimates, staging URLs on neutral domains, clean Git pull requests, and 3 structured QA revision rounds."
                    },
                    {
                        "heading": "Built-in Timezone Advantage",
                        "body": "With only a +1.5 hour difference to UAE (GST) and dedicated morning overlap windows for US East/Central teams, blockers are resolved the same business day rather than waiting 24 hours across continents."
                    },
                ],
                "seo_title": "White-Label Web & Django Pods for UAE & US Agencies | VMD Insights",
                "seo_description": "How digital agencies in Dubai and USA scale delivery capacity safely using confidential white-label engineering pods.",
            },
            {
                "slug": "solving-school-clinic-spreadsheet-chaos-unified-db",
                "title": "Ending Spreadsheet Chaos in Schools & Clinics with Role-Based Web Systems",
                "category": "Vertical Platforms",
                "target_country": "IN",
                "excerpt": "Inside the engineering design behind EduCore OS and CareFlow OS: turning fragmented registers into audited, multi-role portals parents and staff trust.",
                "read_minutes": 5,
                "author_name": "Shreya Singh",
                "author_role": "Creative & Product Experience Head",
                "published_at": date(2026, 12, 1),
                "sections": [
                    {
                        "heading": "One Student or Patient Record, Zero Duplicate Entry",
                        "body": "In many growing schools and polyclinics, inquiry forms live on a static site while admissions sit in Google Sheets, fee payments in manual receipt books, and attendance in WhatsApp messages. Errors multiply wherever staff copy data twice."
                    },
                    {
                        "heading": "Role-Clarity Drives Daily Adoption",
                        "body": "Technology only succeeds when non-technical coordinators love using it. Our Creative and Engineering divisions design uncluttered role views: Admissions Officers see funnels, Accountants issue atomic receipts, and Parents see only their child's verified updates."
                    },
                ],
                "seo_title": "EduCore OS & CareFlow OS Architecture Guide | VMD Insights",
                "seo_description": "How VMD designs clean, role-based Django platforms to replace fragmented spreadsheets in Indian schools and clinics.",
            },
        ]
        for a in articles:
            slug = a.pop("slug")
            InsightArticle.objects.update_or_create(slug=slug, defaults={**a, "is_published": True})
