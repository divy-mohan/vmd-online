# VMD SYSTEM ARCHITECTURE
## Existing Repository Audit, Atomic Design System, Modular Monolith & PostgreSQL Schema

**Document Status:** Living Document — Phase 1 (Audit & Architecture Proposal Pending Approval)  
**Target Stack:** Python 3.12+ • Django 5.x • Django REST Framework • PostgreSQL • Redis • Celery • Bootstrap 5 + Bootstrap Icons • Vanilla Modular JS • Docker • Gunicorn • Nginx  
**Engineering Standards Incorporated:** `E:\Divy\Projects\GitHub\HELP-INSTRUCTIONS\` (`database_resilience.md`, `Enterprise-OTP-System.MD`, `checks.md`, `SSL.MD`, `ui_checks.md`, `ui_effects.md`, `school_system.md`, `clinic_hospital_saas_blueprint.md`)

---

## 1. Existing Repository & Asset Audit

### 1.1 Inspected Locations & Divergence Map
| Location | Git Remote | Role / State | Critical Observation |
|---|---|---|---|
| `e:\Divy\Projects\GitHub\vmd-online` | None initialized yet | Target clean workspace | Currently contains only `docs/instruction.md`. Ideal clean base for the unified VMD v2 ecosystem. |
| `E:\Divy\Projects\GitHub\vmdonline` | `Vedmata-Team/vmdonline.git` | Newer public site fork | Added `clients.css` + 4 live client cards, `sitemap.xml`, `robots.txt`, JSON-LD schema, and `clienthunt/` outbound strategy docs. Accidentally left `DEBUG = True` and omitted `services_overview.css` + `audio.css`. |
| `E:\Divy\Projects\GitHub\vedmata_web_designing` | `divy-mohan/vedmata_web_designing.git` | Earlier production fork | Has `DEBUG = False`, `audio.css`, `services_overview.css`, and longer `web_design.html` (`12.5 KB`) & `seo_services.html` (`13.0 KB`), but lacks `clients` showcase, `robots.txt`, `sitemap.xml`, and `clienthunt/`. |
| `E:\Divy\Vedmata Web Designing` | N/A (Business Asset Archive) | Brand/Ops records | Contains official Udyam PDF (`UDYAM-UP-71-0027077`), FoundrFuse & Professional Writers agreements/quotations, `Broshure.png`, `vmd advertisment.png`, `Sitemap for Vedmata Web Designing.docx`, `Clients_Raw Data.xlsx`, `VPS DATA.xlsx`, `Naturopathy/Camps/*`, `HOME.HTML` (Pragya Store draft), `excel_email.py`. |

### 1.2 Current Django Stack Audit (`vmdonline` / `vedmata_web_designing`)
- **Framework & Libraries (`requirements.txt`):** `Django==5.1.6`, `django-import-export==4.3.5`, `openpyxl==3.1.5`, `pillow==11.1.0`, `python-decouple==3.8`, `qrcode==8.0`, `whitenoise==6.9.0`, `gunicorn==23.0.0`.
- **Apps Present:**
  - `vedmata_web_designing`: Project root (`settings.py`, `settings_rail.py`, `urls.py`, `wsgi.py`, `asgi.py`). Admin URL obscured to `/malik/`.
  - `home`: 2 models (`ContactMessage`, `CareerApplication`), 1 custom widget (`CustomCheckboxSelectMultiple`), 7 public views (`home`, `contact_view`, `career_view`, `thank_you_view`, `terms_view`, `refund_view`, `privacy_view`), Django Admin Excel export via `ExportMixin`.
  - `services`: 0 models, 7 static template views (`services_overview`, `graphic_design`, `web_design`, `seo_services`, `text_to_audio`, `audio_editing`, `video_editing`).
  - `about`: 0 models, 1 static template view (`about_us`). **Not even registered in `INSTALLED_APPS`!**

### 1.3 Confirmed Bugs, Security Risks & Anti-Patterns Found
| Severity | Category | Verified Finding in Existing Codebase | Remediation Required |
|---|---|---|---|
| **CRITICAL** | **Secrets & Debug** | `settings.py` hardcodes `SECRET_KEY = 'django-insecure-...'` and `vmdonline` sets `DEBUG = True` in main settings; `db.sqlite3` (`139 KB`) is committed inside both repos. | Enforce `.env` via `python-decouple` for `SECRET_KEY`, `DEBUG`, `DATABASE_URL`, `REDIS_URL`; remove `db.sqlite3` from VCS; configure PostgreSQL. |
| **CRITICAL** | **International Lead Loss** | `ContactMessage.mobile_number` enforces `RegexValidator(regex=r'^\d{10}$')` and `max_length=10`. This rejects UAE (`+971`, 9 digits) and formatted US/international numbers! | Replace with `country_dial_code` + E.164 phone validator (`7–15` digits) + `country_iso` (`AE`, `US`, `IN`, etc.). |
| **HIGH** | **Broken Assets (404s)** | `base.html` loads non-existent `{% static 'css/darkmode.css' %}` and `{% static 'images/seo-image.jpg' %}`; `vmdonline`'s `services_overview.html` links missing `services_overview.css`! | Consolidate all CSS into modular design-system bundles; remove dead `<link>` tags; add automated CI check verifying 0 missing static files. |
| **HIGH** | **14,031px Logo Bloat** | `static/images/logo.jpeg` is **14,031 × 9,921 px (`1.88 MB`)** and loaded as both `<link rel="icon">` and `og:image`; `contact_bg.png` (`1.22 MB`) & `landing.png` (`701 KB`) are uncompressed. | Convert logo to crisp `< 5 KB` SVG + `32px/180px` PNG favicon + `1200x630` WebP OG card; convert large photos to responsive WebP/AVIF with explicit `width`/`height`. |
| **HIGH** | **Broken Routing & Duplication** | `urls.py` uses `path('about_us', ...)` without trailing slash; `base.html` has duplicate `<meta name="author/robots/og:title/twitter:card">` tags contradicting `vmdonline.in` vs `vedmatawebdesigning.com`. | Normalize trailing slashes + 301 redirects; centralize SEO/Schema context per view with strict canonical URLs. |
| **HIGH** | **Dead/Mismatched UI** | `home.html` "Why Choose Us" wave cards contain `<button class="buttons">Know More</button>` with no `href` or JS action; middle card CSS class is `graphic-design` while copy is about SEO; `about_us.html` has `alt="Abdelrahman Atef"` on an AI-generated neon coding illustration (`TEAM (2).jpg`). | Delete all dead controls, leftover template names, and AI-neon cliché imagery; follow `ui_checks.md` strictly. |
| **HIGH** | **Credibility & Accuracy** | `services_overview.html` and `seo_services.html` claim `150+ Projects Completed`, `98% Client Satisfaction`, `3+ Years Experience` despite Udyam Incorporation date `22/08/2024`; `graphic_design.html` prints dead email `info@vedmatawebdesigning.com` and `href="#"`. | Replace unverified metrics with real verifiable facts (`FoundrFuse`, `Professional Writers`, live client links, Udyam MSME verification, IIT Madras engineering rigor). |
| **MEDIUM** | **Zero Automated Tests & Inline CSP Bug** | All `tests.py` files are empty 63-byte stubs; `vedmata_web_designing`'s `seo_services.html` injected inline CSP `<meta>` `default-src 'self'` which breaks external fonts/CDNs if enabled. | Build pytest/Django test suites (permissions, forms, CRM, tenant isolation) and configure CSP via Django middleware headers cleanly. |

### 1.4 Reusable Assets & Modules vs Missing Ecosystem Modules
- **Reusable Now:** Django 5.1.6 + WhiteNoise + `python-decouple` pattern; `CustomCheckboxSelectMultiple` concept; `ExportMixin` admin export concept; `clienthunt/` market research; `HELP-INSTRUCTIONS/` security, OTP, database resilience, and UI checklists; real quotation/agreement structure (`VMDO/QUO/YYYY/NNN`).
- **Missing Modules Required by Blueprint:**
  1. `accounts` & RBAC (12 user roles, 2FA/OTP via `Enterprise-OTP-System.MD`).
  2. `marketing` (6 division pages, UAE/USA/India country pages, White-Label/Dedicated Teams, Pricing calculator/tables, Verified Case Studies, Insights CMS, Multi-step Consultation/Partnership funnels).
  3. `crm` & `sales` (Country pipelines, companies, contacts, lead scoring, discovery meetings, multi-currency quotation PDF builder, contract approvals).
  4. `projects` & `resources` (Milestones, Kanban tasks, 3-revision cap tracker, staff skills/availability/timesheets).
  5. `portal` (Client-isolated login, deliverables, revision sign-off, invoices, support tickets).
  6. `finance` & `support` & `analytics` (Multi-currency `AED`/`USD`/`INR` invoices, recurring retainers, SLA tickets, executive unit-economics dashboard).

---

## 2. Atomic UI/UX Design System & Motion Specification
*(Designed to decisively surpass `virtualrealdesign.com` on visual authority, typography, accessibility, conversion clarity, and human-crafted finish while avoiding AI-template clichés.)*

### 2.1 Core Philosophy: Why VMD Beats Virtual Real Design (VRD)
VRD relies on a bright cyan/aqua (`#00be96 -> #00beff`) video-bokeh aesthetic with condensed `SQRC` body copy, `Anton` display headers, floating 3D blobs, an outdated `"2025"` hero, an intrusive 3-click portfolio gate, and fails Lighthouse Accessibility (`69`), SEO (`67`), and Agentic Browsing (`0`).  
VMD will project **Executive Engineering Authority + Bespoke Studio Craft**: crisp editorial rhythm, razor-sharp geometric + humanist typography, real workspace/UI previews, transparent regional pricing, WCAG AAA/AA contrast, zero hostile gates, and sub-second LCP.

### 2.2 Centrally Configurable Theme Tokens (`core.BrandTheme` + CSS `:root`)
Allowing the business owner to adjust brand themes centrally from Django Admin (`BrandTheme` model injected into `<style id="vmd-theme-vars">` with Redis caching):

| Token Group | CSS Variable | Proposed Default Value | Contrast & Rationale |
|---|---|---|---|
| **Canvas (Primary Light)** | `--vmd-bg-canvas` | `#F8FAFC` (Porcelain Slate) | Editorial lightness, zero glare, ideal for long-form B2B service evaluation |
| **Surface (Elevated Card)** | `--vmd-bg-surface` | `#FFFFFF` | Crisp separation against `#F8FAFC` with `1px solid #E2E8F0` hairline borders |
| **Surface (Executive Dark)** | `--vmd-bg-dark` | `#0B1120` (Deep Obsidian Navy) | Used deliberately for Hero, Engineering Stack showcase, Agency NDA band, and Footer (rhythmic light/dark cadence) |
| **Surface (Dark Elevated)** | `--vmd-bg-dark-card` | `#111827` | High-contrast dark card surface with `rgba(255,255,255,0.08)` border |
| **Primary Brand Accent** | `--vmd-primary` | `#4F46E5` (Executive Indigo — evolution of VMD's `#760ffc` purple) | Honors VMD's existing purple/indigo heritage while looking trustworthy to US/UAE enterprise buyers |
| **Secondary Growth Accent** | `--vmd-accent` | `#0D9488` (Precision Emerald-Teal) | Signals conversion/growth/verified metrics cleanly without neon overload |
| **Conversion CTA Highlight** | `--vmd-cta-warm` | `#F59E0B` (Amber Gold — dark ink `#0B1120` text, `>= 9:1` contrast) | High-visibility action button inside dark bands / modal primary actions |
| **Ink Primary / Secondary (Light)** | `--vmd-ink` / `--vmd-ink-muted` | `#0F172A` / `#475569` | `#475569` on `#FFFFFF` = **7.58:1** (crushes VRD's failing `3.89:1` `#818181`) |
| **Ink Primary / Secondary (Dark)** | `--vmd-ink-on-dark` / `--vmd-ink-dark-muted` | `#F8FAFC` / `#CBD5E1` | Always `>= 7:1` contrast |
| **Borders & Radii** | `--vmd-radius-sm` / `md` / `lg` / `pill` | `8px` / `14px` / `20px` / `9999px` | Consistent geometry across buttons, inputs, and cards |
| **Elevation Shadows** | `--vmd-shadow-sm` / `md` / `lg` | `0 1px 2px rgba(15,23,42,.05)`, `0 10px 30px -10px rgba(15,23,42,.10)`, `0 24px 48px -12px rgba(15,23,42,.16)` | Subtle physical layering without muddiness |

### 2.3 Typography Scale (Human-Crafted Editorial Hierarchy)
- **Display / Headings:** `'Plus Jakarta Sans'`, system fallback (`-apple-system, sans-serif`) — crisp architectural geometry, variable weights `600/700/800`, tight display tracking `-0.03em`.
- **Body / UI:** `'Inter'`, system fallback — optimal tabular readability at `16px` (`line-height: 1.65`), zero compressed `SQRC` strain.
- **Technical / Metrics / Code / Pricing Figures:** `'JetBrains Mono'` (`font-variant-numeric: tabular-nums`) — for transparent pricing (`AED 6,500`, `$2,800`, `₹35,000`), SLA counters, and invoice IDs (`VMDO/QUO/2026/001`).
- **Fluid Scale (`clamp`):**
  - `H1 (Hero)`: `clamp(2.25rem, 4.2vw, 3.75rem)` | weight `800` | `line-height: 1.08` | tracking `-0.03em`
  - `H2 (Section)`: `clamp(1.75rem, 3vw, 2.65rem)` | weight `700` | `line-height: 1.15` | tracking `-0.025em`
  - `H3 (Card/Block)`: `1.25rem–1.5rem` | weight `600` | `line-height: 1.3`
  - `Eyebrow Tag`: `0.75rem` uppercase | weight `700` | tracking `+0.08em`
  - `Body`: `1rem` (`16px`) / `Lead`: `1.125rem` (`18px`)

### 2.4 Grid, Spacing & Responsive Breakpoints
- **Container Max Width:** `1280px` (`container-xxl` capped cleanly with `clamp(1rem, 4vw, 2.5rem)` horizontal gutter — fixes VRD's awkward `1781px` full-bleed subheadings and `1905px` header sprawl).
- **8px Spacing Scale:** `4, 8, 12, 16, 24, 32, 48, 64, 96, 128px`. Section vertical rhythm: `80px–112px` desktop, `56px–64px` mobile (eliminates "huge empty space" while maintaining breathing room).
- **Breakpoints (Bootstrap 5 aligned):** `<576px` (XS Mobile), `576–767px` (SM), `768–991px` (MD Tablet), `992–1199px` (LG Laptop), `>=1200px` (XL Desktop).
- **Touch Targets:** Minimum `48px × 48px` clickable footprint on all mobile nav items, buttons, tabs, and carousel controls (`ui_checks.md` & Solar `DesignSpec.md`).

### 2.5 Atomic Component Library (Public + Workspace)
- **Header & Navigation:** Single sticky `72px` translucent backdrop header (`backdrop-filter: blur(12px)`), semantic `<ul>`/`<li>`, left brand SVG link (`/`), centered concise nav (**Services ▾**, **Solutions ▾**, **Markets ▾**, **Work**, **Pricing**, **About**), right **Region/Currency Pill (`UAE | USA | India`)** + **"Book Consultation"** CTA button (opens Split Consultation Modal or `/book-consultation/`). Zero overhanging box obscuring hero content on mobile!
- **Mobile Navigation Drawer:** Full-height accessible slide-over `<nav>` with accordion submenus, minimum `48px` rows, clickable `tel:` / `WhatsApp` / `Book Call` sticky mobile action bar, `Escape` key & focus-trap support.
- **Buttons:** Primary Solid (`--vmd-primary`, subtle press `scale(0.98)`, icon arrow glide `translateX(3px)`), Warm Conversion CTA (`--vmd-cta-warm`), Ghost Outline, Disabled Loading Spinner (prevents double submission).
- **Interactive Service / Pricing Switcher:** Animated sliding pill tab (`INR ₹` / `AED د.إ` / `USD $`) updating pricing cards in real time without page reload + pre-filling chosen tier & currency into the consultation modal!
- **Split Consultation Modal (Beating VRD's Modal):**
  - Left column (Dark Obsidian): VMD verifiable credentials (`UDYAM-UP-71-0027077`, `IIT Madras Led Engineering`, `Python/Django Architecture`, `NDA-First White-Label`), plus **real** verified client names/outcomes (zero fake press badges or fake ISO PDFs!).
  - Right column: Clean floating-label / outlined form (`Name`, `Company`, `Country + E.164 Phone`, `Email`, `Need: Agency Partner / Startup MVP / SME / EduCore OS`, `Message`) + explicit **SLA badge** (*"Business-day response within 4 hours across UAE/US/India overlap windows"*).
- **Iconography Rule:** Exclusively **Bootstrap Icons** (`bi bi-*`) per `docs/instruction.md` Section 7 — NO mixed FontAwesome/Themify/emoji icons inside professional cards.

### 2.6 Purposeful Motion System (Aligned with `HELP-INSTRUCTIONS/ui-and-frontend/ui_effects.md`)
- **Tier 1 (Global Safe Defaults):**
  - `IntersectionObserver` scroll-reveal (`opacity: 0 -> 1`, `translateY(16px -> 0)`, `450ms cubic-bezier(0.22, 1, 0.36, 1)`), staggered `60ms` across grids.
  - Card hover micro-lift (`translateY(-4px)` + border highlight) and arrow nudge inside CTAs.
  - Animated underline/sliding pill indicator on country/currency/service tabs.
  - Top scroll progress bar on long case studies & documentation pages.
  - Form submission loading state + toast feedback + inline field validation (zero layout shift).
- **Tier 2 (Selective Brand Character — Hero & Interactive Showcase):**
  - Subtle animated CSS radial mesh highlight behind hero engineering preview (pure CSS GPU transform/opacity, zero heavy `<video>` auto-download blocking LCP!).
  - Interactive **VMD Workspace / Client Portal Preview Switcher** in hero (tabs showing live clean UI architecture: *CRM Pipeline*, *Milestone Tracker*, *EduCore OS* — interactive DOM tabs instead of static tilted phone PNGs!).
  - Magnetic primary hero CTA (disabled cleanly on `pointer: coarse` touch devices).
  - Number counter roll-up **only** for real measurable architecture/performance metrics (e.g., `0.8s` Target LCP, `6` Divisions, `3` Regions, `12` RBAC Roles) — never fabricated client totals.
- **Mandatory Accessibility Rule:** Full `@media (prefers-reduced-motion: reduce)` override collapsing transforms/durations to `0.01ms`; zero scroll hijacking; never block right-click or DevTools (`VRD` anti-pattern removed!).

---

## 3. Application Architecture (Modular Monolith)

Following `docs/instruction.md` Section 9 (*"Start with a modular monolith... Do not introduce microservices unless an actual scaling requirement justifies them"*) and `HELP-INSTRUCTIONS`:

```text
                        ┌────────────────────────────────────┐
                        │  Cloudflare / Nginx Reverse Proxy  │
                        │  TLS 1.3 + X25519MLKEM768 + WAF    │
                        │  Rate Limit + Static/WebP Cache    │
                        └─────────────────┬──────────────────┘
                                          │
              ┌───────────────────────────┴───────────────────────────┐
              ▼                                                       ▼
┌──────────────────────────────┐                        ┌──────────────────────────────┐
│  Django Web Workers (Gunicorn)│                        │  Celery Workers & Beat       │
│  ├── Public Marketing (/)    │                        │  ├── Async Email & WhatsApp  │
│  ├── Country Funnels (/ae..) │                        │  ├── OTP Delivery Workers    │
│  ├── Auth & OTP (/auth/)     │                        │  ├── Quotation PDF Builder   │
│  ├── VMD Workspace (/app/)   │                        │  ├── Follow-up & SLA Alerts  │
│  ├── Client Portal (/portal/)│                        │  └── Scheduled DB Backups    │
│  └── DRF API (/api/v1/)      │                        └──────────────┬───────────────┘
└──────────────┬───────────────┘                                       │
               │                                                       │
     ┌─────────┴───────────────────┬───────────────────────────┐       │
     ▼                             ▼                           ▼       ▼
┌────────────────────┐   ┌───────────────────┐       ┌───────────────────────┐
│ PostgreSQL 16      │   │ Redis 7           │       │ S3-Compatible Storage │
│ (PgBouncer Pooled) │   │ • Singleflight    │◄──────┤ • Client Deliverables │
│ • Source of Truth  │   │ • Rate Limits     │       │ • Quotations/Invoices │
│ • Audit Log        │   │ • Celery Broker   │       │ • Signed Contracts    │
└────────────────────┘   └───────────────────┘       └───────────────────────┘
```

### 3.1 Django Modular App Layout (`e:\Divy\Projects\GitHub\vmd-online\src\` or root project)
1. **`apps/core`**: `BrandTheme`, `CountryConfig`, `CurrencyRate`, `SystemAuditLog`, healthcheck `/healthz` & readiness `/readyz`, custom error pages (`401`, `403`, `404`, `500`), Redis singleflight cache helper (`database_resilience.md`), security headers middleware.
2. **`apps/accounts` & `apps/otp`**: Custom `User` (email login, `role`, `department`, `timezone`), 12-role permission decorators/DRF mixins, reusable HMAC-hashed OTP module (`Enterprise-OTP-System.MD`: `secrets`-generated OTP, 5-min TTL, 5 max attempts, rate limiting, async Celery worker dispatch).
3. **`apps/marketing`**: `ServiceDivision`, `ServiceOffering`, `PricingTier` (regional `AED`/`USD`/`INR`), `CaseStudy` (with `is_verified_client` vs `is_demo_blueprint` flag!), `BlogPost`, `Testimonial` (strictly requiring `verified_source_url` or approval), `CountryLandingPage`, `ConsultationEnquiry`.
4. **`apps/crm`**: `Lead`, `Company`, `Contact`, `CountryPipeline`, `PipelineStage`, `LeadActivity`, `FollowUpTask`, `LeadAssignmentRule` (auto-routes UAE/USA/India leads).
5. **`apps/sales`**: `DiscoveryMeeting`, `RequirementSpec`, `Quotation` (`VMDO/QUO/YYYY/NNN`), `QuotationLineItem`, `DiscountApproval`, `Contract` (with MSA/White-Label NDA flags), `CommissionRule`.
6. **`apps/projects`**: `Project`, `Milestone`, `Task`, `Subtask`, `DeliverableFile`, `RevisionRequest` (enforces 3 included revisions + paid change-order tracking), `ClientApproval`.
7. **`apps/resources`**: `EmployeeProfile`, `Skill`, `Department`, `AvailabilitySlot`, `LeaveRequest`, `TimesheetEntry`, `UtilizationSnapshot`.
8. **`apps/portal`**: Strictly tenant-scoped Client Portal views (`/portal/`) — Overview, Tasks/Requests, Deliverables Approval, Invoices, Support Tickets, Progress Reports.
9. **`apps/finance`**: `Invoice`, `InvoicePayment`, `RecurringRetainer`, `Expense`, `CurrencySnapshot`, webhook-verified payment reconciliation (Razorpay for India, Stripe/Wise/Wire manual verification for UAE/USA — idempotent ledger rules from `school_system.md`).
10. **`apps/support`**: `SupportTicket`, `TicketReply`, `SLAPolicy`, `ClientFeedback`.
11. **`apps/analytics`**: Aggregated KPI views & CSV/Excel exports (Leads by Country/Source, Conversion Rate, Revenue by Country/Service, MRR, Profitability, Utilization, Client Retention).

### 3.2 Production Hardening Standards (from `HELP-INSTRUCTIONS`)
- **Database Resilience (`database_resilience.md`):** PgBouncer connection budget, Redis cache-aside with distributed lock (`SET lock_key token NX PX` + Lua compare-and-delete) for public catalog/pricing/theme reads, `transaction.on_commit()` cache invalidation, `select_related`/`prefetch_related` enforced in all views/serializers.
- **Security & Audits (`checks.md` & `SSL.MD`):**
  - HTTPS enforced (`SECURE_SSL_REDIRECT`, HSTS `max-age=31536000; includeSubDomains; preload`), `CSRF_COOKIE_SECURE`, `SESSION_COOKIE_SECURE`.
  - TLS 1.3 + Post-Quantum Hybrid Key Exchange readiness (`X25519MLKEM768` at Cloudflare/Nginx edge) & Chrome March 15, 2027 CA compliance check (verifying leaf vs intermediate CA signing keys).
  - Rate limiting on `/contact/`, `/consultation/`, `/auth/login/`, `/api/otp/` backed by Redis.
  - Immutable `SystemAuditLog` for sensitive actions (discounts, approvals, role edits, invoice payments, exports, deletions).

---

## 4. Database Schema Proposal (PostgreSQL)

*(Normalized relational schema designed for multi-currency commercial precision, full auditability, and strict client-row isolation.)*

### 4.1 Core, Configuration & Auth
- **`core_country`**: `id`, `iso_code` (`AE`, `US`, `IN` - PK/unique), `name`, `currency_code` (`AED`, `USD`, `INR`), `currency_symbol`, `dial_code`, `timezone`, `default_sales_owner_id` (FK -> User), `is_active`.
- **`core_brand_theme`**: `id`, `name`, `is_active`, `primary_hex`, `accent_hex`, `cta_hex`, `bg_canvas_hex`, `bg_dark_hex`, `heading_font`, `body_font`, `updated_by_id`, `updated_at`.
- **`core_audit_log`**: `id` (UUID), `actor_id` (FK -> User, nullable), `action_type`, `target_model`, `target_id`, `before_json` (JSONB), `after_json` (JSONB), `ip_address`, `user_agent`, `created_at` (indexed `(target_model, target_id)` & `created_at`).
- **`accounts_user`**: `id` (UUID), `email` (unique), `full_name`, `phone_e164`, `role` (enum of 12 roles), `country_id`, `timezone`, `is_active`, `is_mfa_enabled`, `created_at`.
- **`otp_challenge`**: `id` (UUID), `recipient_hash`, `channel` (`EMAIL`/`SMS`), `purpose`, `otp_hmac_hash`, `attempts`, `max_attempts` (5), `expires_at`, `consumed_at`, `idempotency_key` (unique), `status`.

### 4.2 Public Marketing & Product Catalog
- **`marketing_division`**: `id`, `slug`, `code` (`STRATEGY`, `CREATIVE`, `DIGITAL`, `TECHNOLOGY`, `GROWTH`, `MANAGED`), `name`, `tagline`, `summary`, `availability_status` (`AVAILABLE`/`PARTNER_STAGED`), `sort_order`.
- **`marketing_service`**: `id`, `division_id` (FK), `slug`, `title`, `problem_statement`, `ideal_for`, `deliverables_json`, `process_steps_json`, `is_published`.
- **`marketing_pricing_tier`**: `id`, `service_id` (FK nullable), `offer_type` (`PROJECT`/`RETAINER`/`DEDICATED_RESOURCE`/`WHITE_LABEL`/`PRODUCT`), `country_id` (FK -> `core_country`), `tier_name`, `currency_code`, `price_min` (Decimal `12,2`), `price_max` (Decimal `12,2`), `billing_cycle` (`ONE_TIME`/`MONTHLY`/`ANNUAL`), `features_json`, `is_published`.
- **`marketing_case_study`**: `id`, `slug`, `title`, `client_name`, `client_url`, `country_id`, `industry`, `record_type` (`VERIFIED_CLIENT`/`ENGINEERING_DEMO`), `is_client_approved`, `problem`, `solution`, `architecture_stack_json`, `outcomes_json`, `thumbnail_webp`, `is_published`.
- **`marketing_blog_post`**: `id`, `slug`, `title`, `category`, `target_country_id` (nullable), `excerpt`, `body_markdown`, `seo_title`, `seo_meta_desc`, `author_id`, `published_at`, `status`.

### 4.3 CRM & Sales Pipeline
- **`crm_company`**: `id` (UUID), `name`, `website`, `country_id`, `industry`, `company_size`, `is_agency_partner`, `owner_id` (FK -> User), `created_at`.
- **`crm_contact`**: `id` (UUID), `company_id` (FK), `full_name`, `email` (indexed), `phone_e164`, `job_title`, `is_decision_maker`, `portal_user_id` (OneToOne -> User, nullable).
- **`crm_lead`**: `id` (UUID), `source` (`WEBSITE_CONTACT`, `WHITE_LABEL_FUNNEL`, `CONSULTATION`, `LINKEDIN`, `REFERRAL`, `OUTBOUND_LOOM`), `country_id` (FK, indexed), `pipeline_code` (`UAE_AGENCY`, `UAE_SME`, `USA_AGENCY`, `USA_STARTUP`, `INDIA_EDUCORE`, `INDIA_DIGITAL`), `stage` (enum: `NEW`, `QUALIFIED`, `DISCOVERY_BOOKED`, `PROPOSAL_SENT`, `NEGOTIATION`, `WON`, `LOST`), `company_id` (FK nullable), `contact_name`, `email`, `phone_e164`, `service_interest_json`, `budget_band`, `currency_code`, `timeline`, `assigned_to_id` (FK -> User, indexed), `lost_reason`, `utm_json`, `created_at`. *(Composite index: `(country_id, stage, assigned_to_id)`)*
- **`crm_activity`**: `id`, `lead_id` (FK), `actor_id` (FK), `activity_type` (`CALL`, `EMAIL`, `WHATSAPP`, `MEETING`, `NOTE`, `STAGE_CHANGE`), `summary`, `due_at`, `completed_at`.
- **`sales_quotation`**: `id` (UUID), `quote_number` (unique, e.g., `VMDO/QUO/2026/001`), `lead_id` (FK), `company_id` (FK), `currency_code`, `subtotal`, `discount_percent`, `tax_rate`, `total_amount`, `valid_until`, `approval_status` (`DRAFT`, `PENDING_APPROVAL`, `APPROVED`, `SENT`, `ACCEPTED`, `REJECTED`), `approved_by_id` (FK nullable), `payment_terms_json`, `created_by_id`.
- **`sales_quotation_item`**: `id`, `quotation_id` (FK), `division_id` (FK), `title`, `description`, `quantity`, `unit_price`, `line_total`.
- **`sales_contract`**: `id` (UUID), `quotation_id` (FK), `company_id` (FK), `contract_type` (`CLIENT_MSA`, `WHITE_LABEL_NDA`, `DEDICATED_RESOURCE`, `SUBCONTRACTOR`), `status` (`DRAFT`, `SENT`, `SIGNED`, `EXPIRED`), `signed_pdf_key`, `signed_at`, `ip_ownership_transferred` (bool), `warranty_days` (default 30).

### 4.4 Projects, Resources, Portal, Finance & Support
- **`projects_project`**: `id` (UUID), `code` (unique `PRJ-YYYY-NNN`), `company_id` (FK, indexed), `contract_id` (FK nullable), `title`, `project_manager_id` (FK -> User), `is_white_label` (bool), `status` (`PLANNING`, `ACTIVE`, `CLIENT_REVIEW`, `ON_HOLD`, `COMPLETED`, `CANCELLED`), `included_revisions` (default 3), `used_revisions` (default 0), `start_date`, `target_end_date`.
- **`projects_milestone`**: `id`, `project_id` (FK), `title`, `due_date`, `status`, `client_approved_at`, `approved_by_id`.
- **`projects_task`**: `id`, `project_id` (FK), `milestone_id` (FK nullable), `parent_task_id` (self-FK for subtasks), `title`, `description`, `priority`, `status` (`BACKLOG`, `IN_PROGRESS`, `QA_REVIEW`, `CLIENT_UAT`, `DONE`), `assignee_id` (FK -> User), `due_date`, `is_client_visible` (bool).
- **`projects_deliverable`**: `id`, `project_id` (FK), `milestone_id` (FK nullable), `title`, `s3_object_key`, `version`, `uploaded_by_id`, `client_status` (`PENDING`, `APPROVED`, `CHANGES_REQUESTED`), `created_at`.
- **`resources_employee`**: `id`, `user_id` (OneToOne), `department`, `designation`, `weekly_capacity_hours` (default 40), `skills_json`, `hourly_internal_cost`, `is_active`.
- **`resources_timesheet`**: `id`, `employee_id` (FK), `project_id` (FK), `task_id` (FK nullable), `work_date`, `hours` (Decimal `5,2`), `is_billable`, `notes`. *(Unique constraint / index on `(employee_id, work_date, project_id)`)*
- **`finance_invoice`**: `id` (UUID), `invoice_number` (unique `VMD/INV/YYYY/NNN`), `company_id` (FK, indexed), `project_id` (FK nullable), `retainer_id` (FK nullable), `currency_code`, `subtotal`, `tax_amount`, `total_amount`, `amount_paid`, `status` (`DRAFT`, `ISSUED`, `PARTIALLY_PAID`, `PAID`, `OVERDUE`, `VOID`), `due_date`, `issued_at`.
- **`finance_payment`**: `id` (UUID), `invoice_id` (FK), `gateway` (`RAZORPAY`, `STRIPE`, `BANK_TRANSFER`, `WISE`, `UPI`), `gateway_txn_id` (unique nullable — webhook idempotency!), `amount`, `currency_code`, `status` (`PENDING`, `VERIFIED`, `FAILED`, `REFUNDED`), `paid_at`, `verified_by_id` (FK nullable).
- **`finance_retainer`**: `id`, `company_id` (FK), `title`, `currency_code`, `monthly_fee`, `billing_day`, `status` (`ACTIVE`, `PAUSED`, `CANCELLED`), `next_invoice_date`.
- **`finance_expense`**: `id`, `project_id` (FK nullable), `category` (`INFRASTRUCTURE`, `SUBCONTRACTOR`, `ADS`, `SOFTWARE`, `PAYROLL`), `currency_code`, `amount`, `incurred_on`, `vendor_name`, `receipt_key`.
- **`support_ticket`**: `id` (UUID), `ticket_number` (unique), `company_id` (FK, indexed), `project_id` (FK nullable), `created_by_id` (FK), `assigned_to_id` (FK nullable), `priority` (`LOW`, `MEDIUM`, `HIGH`, `URGENT`), `status` (`OPEN`, `IN_PROGRESS`, `WAITING_CLIENT`, `RESOLVED`, `CLOSED`), `sla_first_response_due`, `sla_resolution_due`, `first_responded_at`, `resolved_at`, `csat_rating` (1–5 nullable).

---

## 5. Role & Permission Matrix (12 Roles + Strict Tenant Isolation)

| Module / Action | Super Admin | Founder / Owner | Sales Mgr | Sales Exec | Project Mgr | Developer / Designer | Marketing Spec | Finance Mgr | Support Exec | Client Admin | Client Member |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Theme, Country & System Config** | CRUD | R/Edit | — | — | — | — | — | — | — | — | — |
| **Public CMS / Case Studies / Blog** | CRUD | CRUD | R | — | R | — | CRUD | — | — | — | — |
| **CRM Leads & Companies** | All | All | All | Assigned / Country | R (Won) | — | R (Attr) | — | — | — | — |
| **Quotations & Discount Approvals** | All | Approve All | Create + Approve <=10% | Draft Only | R (Scope) | — | — | R | — | Own Quote View/Accept | — |
| **Contracts & White-Label NDAs** | All | All | Create/View | View Assigned | R (SLA) | — | — | R | — | Own Company | — |
| **Projects, Milestones & Tasks** | All | All | R (Won) | — | CRUD | Assigned Projects (R/Update Tasks) | Assigned Growth Tasks | R | R (Linked) | Own Company (Visible Only) | Own Company Assigned |
| **Internal Cost / Timesheet Margin** | All | All | — | — | View Project Hrs | Own Timesheet Only | Own Timesheet Only | All | — | **NEVER** | **NEVER** |
| **Invoices, Payments & Expenses** | All | All | — | — | View Milestone Paid | — | — | CRUD + Reconcile | — | Own Invoices/Pay | View (if granted) |
| **Support Tickets & SLA** | All | All | — | — | Assigned | Assigned Bugs | — | — | All Assigned | Own Tickets | Own Tickets |
| **Executive Analytics & Audit Logs** | All | All | Sales KPI | Own Pipeline | Delivery KPI | — | Growth KPI | Finance KPI | SLA KPI | Own Project Report | — |

### Non-Negotiable Isolation Rules
1. **Strict Tenant Query Filtering:** Every `/portal/*` and client API query MUST filter `company_id == request.user.contact.company_id` at the manager/service layer — never relying solely on UI hiding.
2. **White-Label Confidentiality:** When `Project.is_white_label = True`, deliverables, staging links, and generated PDFs omit internal subcontractor/freelancer details and enforce NDA access logging.
3. **Approval Gates:** Discounts above `10%`, contract overrides, invoice voids/refunds, and role promotions require `Founder / Owner` or `Super Admin` approval and write an immutable `SystemAuditLog` entry.
4. **Hidden Internal Fields:** `Client Admin` and `Client Member` can never read `Lead.lost_reason`, `CRM` internal notes, `Employee.hourly_internal_cost`, `Finance.Expense`, or other clients' records (enforced via automated permission tests returning `403`/`404`).
