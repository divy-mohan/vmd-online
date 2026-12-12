# VMD Website Sitemap, Conversion Wireframes & UI/UX Design System

**Project:** VMD (`vmdonline.in` / Vedmata Web Designing)  
**Design Standard:** International B2B Digital Agency — Conversion-First, Modular, Centrally Themeable, Zero AI-Template Clutter  
**References:** `docs/instruction.md`, `HELP-INSTRUCTIONS/ui-and-frontend/ui_checks.md`, `HELP-INSTRUCTIONS/ui-and-frontend/ui_effects.md`, `docs/COMPETITOR_TEARDOWN_VRD.md`

---

## 1. Information Architecture & Complete Sitemap

> **Rule:** Separate the **Public Marketing Website** (sells VMD services & converts international/domestic leads) from **VMD Workspace** (`/workspace/*`, operates the company & client portal). Never create hundreds of thin SEO doorway pages; every route must deliver genuine commercial value.

### 1.1 Public Marketing Website Sitemap

| Group | Route | Purpose & Primary Audience | Priority |
|---|---|---|---|
| **Core** | `/` | **Home** — Positioning, 6 divisions, Agency/Startup/SME routing, UAE/USA/India country selector, verified portfolio, Workspace preview, consultation CTA | P0 |
| **Core** | `/about/` | **About VMD** — IIT-backed engineering story, real leadership profiles, MSME Udyam credential, delivery philosophy, transparency pledge | P0 |
| **Core** | `/contact/` | **Contact** — Smart segmented enquiry form (country/currency/service/budget/timeline), clickable `tel:`, `mailto:`, WhatsApp deep link, response SLA | P0 |
| **Core** | `/book-consultation/` | **Book a Consultation** — Dedicated discovery call scheduling & qualification brief capture | P0 |
| **Services Hub** | `/services/` | **All 6 Service Divisions** — Strategy, Creative, Digital, Technology, Growth, Managed Services + 5 productized offers | P0 |
| **Division 1** | `/services/strategy/` | **VMD Strategy** — Digital transformation, tech consulting, product discovery, business process analysis, technical audits | P0 |
| **Division 2** | `/services/creative/` | **VMD Creative** — Brand identity, logo design, graphic design, UI/UX design, pitch decks, social & marketing collateral | P0 |
| **Division 3** | `/services/digital/` | **VMD Digital** — Business & corporate websites, e-commerce, landing pages, CMS, website redesign, SEO architecture | P0 |
| **Division 4** | `/services/technology/` | **VMD Technology** — Custom Python/Django apps, SaaS engineering, CRM/ERP systems, APIs, business automation, mobile backends | P0 |
| **Division 5** | `/services/growth/` | **VMD Growth** — Technical & local SEO, Google Ads, Meta Ads, social media management, content marketing, CRO, analytics | P0 |
| **Division 6** | `/services/managed-services/` | **VMD Managed Services** — Website/app maintenance, VPS & cloud infrastructure, DB maintenance, security updates, backups, SLAs | P0 |
| **Productized Offers** | `/dedicated-teams/` | **Dedicated Virtual Resources** — Virtual Dedicated Designer, Developer, Marketing Specialist, Dedicated Technology Team | P0 |
| **Productized Offers** | `/partnerships/white-label/` | **Agency Partnership & White-Label Landing Page** — Built for UAE & USA marketing/branding agencies | P0 |
| **Customer Solutions** | `/solutions/startups/` | **Startup & SaaS Development Landing Page** — Product discovery, MVP engineering, Django/API backends, mobile app integration | P0 |
| **Customer Solutions** | `/solutions/sme/` | **SME Digital Solutions Landing Page** — Website + CRM/ERP + automation + growth retainers | P0 |
| **Industries** | `/industries/` | **Industries Hub** — Real Estate, Coaching & Education (**EduCore OS**), Healthcare (**CareFlow OS**), E-Commerce & Wellness, Travel & Hospitality, SaaS & Startups | P1 |
| **Country Markets** | `/uae/` | **UAE Digital Agency** — Dubai, Abu Dhabi, Sharjah focus; AED display; agency white-label, real estate tech, corporate sites, ERP/CRM | P0 |
| **Country Markets** | `/usa/` | **USA Digital Agency** — NY, TX, FL, CA focus; USD display; white-label dev, dedicated engineers, SaaS/API builds, startup MVPs | P0 |
| **Country Markets** | `/india/` | **India Digital Solutions** — INR display; EduCore OS, custom Django ERP, business websites, automation, coaching/SME growth | P0 |
| **Proof** | `/work/` | **Portfolio & Case Studies Hub** — Filterable verified projects + clearly marked Demonstration Blueprints | P0 |
| **Proof** | `/work/<slug>/` | **Case Study / Demo Detail** — Problem, architecture/design choices, real deliverables, live link / demo preview | P1 |
| **Pricing** | `/pricing/` | **Pricing & Engagement Models** — Country currency switcher (`AED` / `USD` / `INR`), project vs retainer vs dedicated team vs white-label comparison | P0 |
| **Insights** | `/insights/` & `/insights/<slug>/` | **Insights / Blog** — Engineering, SEO, product discovery, agency scaling articles | P1 |
| **Company** | `/careers/` | **Careers & Sales Partner Program** — Structured roles, commission/affiliate partnership application, real role specs | P1 |
| **Legal & System** | `/privacy/`, `/terms/`, `/refund/`, `404`, `401`, `403`, `500` | Legal policies + branded error pages with home redirect (fixing legacy `refund.html` black-text-on-dark bug!) | P0 |

### 1.2 Internal Application Sitemap (`VMD Workspace` — Separate Auth Shell)

* `/workspace/login/` (session/2FA/OTP ready)
* `/workspace/` (Role-scoped executive/operations dashboard)
* `/workspace/crm/` (Leads, Companies, Contacts, Country Pipelines UAE/USA/IN, Follow-ups, Activity History)
* `/workspace/sales/` (Discovery Meetings, Requirements, Quotation Builder, Proposals, Contracts, Commissions)
* `/workspace/projects/` (Projects, Milestones, Kanban Tasks, Subtasks, File Attachments, Client Approvals)
* `/workspace/resources/` (Team Roster, Skills, Allocation, Leave, Timesheets, Utilization)
* `/workspace/finance/` (Quotations, Multi-Currency Invoices AED/USD/INR, Retainers, Payments, Expenses, Profitability)
* `/workspace/support/` (Tickets, Priorities, SLAs, Resolution History)
* `/workspace/analytics/` (Country/Source Funnel, Conversion, Revenue by Division, Utilization, Retention)
* `/portal/` (Isolated **Client Portal** — Client Admin & Client Member view ONLY their own projects, deliverables, approvals, invoices, tickets)

---

## 2. Conversion Architecture (The Mandatory 7-Question Page Spec)

Every major service page, country landing page, and customer-type landing page MUST answer these **7 conversion questions** in clean visual sequence:

1. **What problem do we solve?** — Hero / Problem framing in client language (zero generic fluff).
2. **Who is this for?** — Explicit buyer ICP callout (e.g., *"Built for Dubai Marketing Agencies scaling dev capacity"* or *"For US SaaS Founders needing reliable Django + API velocity"*).
3. **What do we deliver?** — Concrete deliverables list, technical stack, and clear separation between included vs optional add-ons.
4. **How do we work?** — Transparent 4–6 step delivery workflow (Discovery → Architecture/UI → Incremental Build → QA Gate → Launch → Managed Support).
5. **What does engagement look like?** — Commercial model options (Fixed Scope / Monthly Retainer / Dedicated Resource / White-Label) + realistic timelines & currency-aware starting bands.
6. **Why should a customer trust us?** — Real engineering foundation (`Built by IITians`), legal registration (`MSME Udyam`), verified delivered projects (or clearly labeled demo blueprints), security/QA checklists, and NDA/IP ownership clarity.
7. **What is the next action?** — Frictionless single-goal primary CTA (*"Book a 20-Min Discovery Call"* / *"Request White-Label Rate Card"*) + instant WhatsApp / email option.

---

## 3. Wireframe Blueprints for Flagship Pages

### 3.1 Homepage Wireframe (`/`)
1. **Top Utility Strip (Subtle, Non-Cluttered)**: Market switcher (`Global | UAE (AED) | USA (USD) | India (INR)`) + direct `mailto:` / WhatsApp quick action.
2. **Primary Header (Sticky `72px`)**: VMD geometric brand mark + `VMD` wordmark (left) | `Services ▾`, `Solutions ▾`, `Markets ▾`, `Work`, `Pricing`, `About` (center) | `Book Consultation` primary CTA + `Client Portal` subtle link (right). Mobile: off-canvas drawer with full touch targets (`>= 48px`).
3. **Hero Section (Split Asymmetric Layout — Surpasses VRD's noisy video hero)**:
   - Left (7 cols): Eyebrow pill (`"Full-Service Digital Growth & Engineering Partner"`) • Display `<h1>`: *"Strategy, Design, Code & Growth — Engineered Under One Roof."* • Concise value subtext addressing Agencies, Startups, and SMEs • Dual CTAs (`Book Discovery Call` + `Explore White-Label Partnerships`) • Honest Trust Line (`Registered Indian MSME • Built by IITians • NDA & Source-Code Ownership`).
   - Right (5 cols): Clean interactive **VMD Ecosystem Preview Card** showing the 6 Divisions + a live interactive toggle previewing **VMD Workspace** (Milestone Tracker + Multi-Currency Delivery Portal) — cleanly rendered in crisp vector/UI chrome, zero stock AI illustrations.
4. **3-Track Buyer Router ("Who Are You Building For?")**:
   - Interactive 3-card selector routing immediately to `/partnerships/white-label/` (Agencies), `/solutions/startups/` (Startups/SaaS), and `/solutions/sme/` (SMEs).
5. **The 6 Service Divisions (`3x2` Bento/Architectural Grid)**:
   - Clean, high-contrast cards for **VMD Strategy**, **VMD Creative**, **VMD Digital**, **VMD Technology**, **VMD Growth**, **VMD Managed Services** — each showing 3 core deliverables, target fit, and direct link to its detail page (fixing VRD's duplicate text and VMD's dead `Know More` buttons).
6. **Country Market Selector (`UAE | USA | India`)**:
   - Interactive tabbed section switching messaging, priority offers, time-zone overlap, and currency preview (`AED`, `USD`, `INR`) without reloading — deep-linking to `/uae/`, `/usa/`, `/india/`.
7. **Verified Work & Demonstration Blueprints**:
   - Filterable grid separating **Delivered Client Work** (Youthcell UP, Neem Karoli Travellers, Swasti Naturals, Mukti Foundation, FoundrFuse, Professional Writers) from **Clearly Labeled Product Blueprints / Demos** (`EduCore OS`, `CareFlow OS`, `Solar Quote Demo`).
8. **Design Smarter With Dedicated Talent + VMD Workspace**:
   - Inspired by VRD's `VDGD + VDOC` hook, upgraded for full-stack agency buyers: **Dedicated Designer / Developer / Team** backed by **VMD Workspace** (live milestones, QA checklists, ticketing, transparent billing).
9. **6-Step Delivery & QA Standard + Tech Stack Strip**:
   - Shows why VMD beats template agencies: Python/Django, PostgreSQL, Redis, Bootstrap 5, Automated QA, Security/TLS Hygiene.
10. **Smart Segmented Consultation Section + 4-Column Structured Footer**:
    - Single clean form supporting international phone codes (`+971`, `+1`, `+91`), market selection, service division checkboxes, and budget band, plus accessible 4-column footer with auto-updating copyright year.

### 3.2 Key Conversion Landing Page Wireframes
* **Agency Partnership (`/partnerships/white-label/`)**: Pain (overloaded creative/dev pipeline, unreliable freelancers) → White-label NDA & client-safe delivery workflow → Tech & Creative capabilities table → Dedicated capacity vs per-project white-label model → Security/IP guarantee → Request Agency Rate Card CTA.
* **Startup Development (`/solutions/startups/`)**: Idea-to-MVP clarity → Discovery + UI/UX + Django/DRF + Mobile API stack → Sprint cadence & milestone demos → Transparent MVP tiers → FoundrFuse architecture showcase → Book Product Discovery Call.
* **SME Digital Solutions (`/solutions/sme/`)**: Fragmented tools & slow websites → Integrated Website + CRM/ERP + SEO/Ads + Managed Maintenance → Industry packages (Real Estate, Clinics, Schools, Coaching, Retail) → Verified local/national builds → Request Business Audit.

---

## 4. Centrally Themeable Visual Design System

> **Directive from `docs/instruction.md`:** *"Allow the business owner to change brand themes centrally in the future."*  
> **Strategy:** Define ALL colors, fonts, spacing, radii, shadows, and motion tokens in a single `static/css/tokens.css` using CSS Custom Properties (`:root` + `[data-theme="..."]`), plus an optional Django `SiteThemeConfig` model/context processor in Phase 2 so the owner can switch accent palettes centrally from Admin/Workspace.

### 4.1 Color System (High-Contrast Executive Brand Identity)

Reconciling VMD's existing violet-indigo heritage (`#760ffc` in `vmdonline` / `VWD` logo) with serious international B2B agency clarity (light-mode primary surface for executive trust, optional refined dark sections for contrast):

| CSS Token | Default Value (Executive Light + Royal Indigo) | Purpose & WCAG Check |
|---|---|---|
| `--vmd-bg-page` | `#FFFFFF` | Primary page canvas |
| `--vmd-bg-surface` | `#F8FAFC` | Subtle alternating section background |
| `--vmd-bg-elevated` | `#FFFFFF` | Cards, modals, dropdowns |
| `--vmd-bg-dark` | `#0B1120` | High-contrast hero accent / Workspace sidebar / footer |
| `--vmd-bg-dark-elevated` | `#111A2E` | Dark section cards & code/architecture blocks |
| `--vmd-brand-primary` | `#5B21B6` (Deep Royal Violet — refined from `#760ffc` for readability) | Primary brand anchor, active states, key icons |
| `--vmd-brand-primary-hover` | `#4C1D95` | Hover/pressed state (`> 7:1` contrast with `#FFFFFF`) |
| `--vmd-brand-accent` | `#0F766E` (Teal-Emerald) / `#2563EB` (Cobalt) | Secondary highlight for tech/growth indicators |
| `--vmd-brand-highlight` | `#EEF2FF` | Soft tint badges & eyebrow pills |
| `--vmd-text-primary` | `#0F172A` | Headings & primary body copy (`17.4:1` on `#FFFFFF`) |
| `--vmd-text-secondary` | `#475569` | Subheadings, descriptions (`7.5:1` on `#FFFFFF`) |
| `--vmd-text-muted` | `#64748B` | Captions, metadata (`4.7:1` on `#FFFFFF` — passes AA!) |
| `--vmd-text-on-dark` | `#F8FAFC` | Text on `#0B1120` (`18.1:1`) |
| `--vmd-border-subtle` | `#E2E8F0` | Card borders, dividers, table rules |
| `--vmd-success` / `--vmd-warning` / `--vmd-danger` | `#15803D` / `#B45309` / `#B91C1C` | Form validation, SLA badges, Workspace statuses (always paired with text/icon!) |

*Note on Legacy Dark Mode:* If a dark theme toggle is retained (`[data-theme="dark"]`), all text, policy cards, and forms MUST inherit semantic tokens (`var(--vmd-text-on-dark)`), eliminating the legacy `refund.html` bug (`style="color: black;"` on a dark card).

### 4.2 Typography Scale (Google Fonts / Self-Hosted WOFF2)

* **Display / Headings (`--vmd-font-display`)**: `'Plus Jakarta Sans', 'Poppins', system-ui, sans-serif` — modern, geometric, engineered warmth; replaces VRD's hard-to-scan all-caps `SQRC` and overly compressed `Anton`.
* **Body / UI (`--vmd-font-body`)**: `'Inter', 'Poppins', system-ui, sans-serif` — crisp numeric alignment (`font-variant-numeric: tabular-nums`) for AED/USD/INR pricing tables and Workspace tables.
* **Code / Metric Tags (`--vmd-font-mono`)**: `'JetBrains Mono', monospace` — technical audit tags, API specs, ticket IDs.

| Role | Fluid Size (`clamp`) | Weight | Line Height | Letter Spacing |
|---|---|---|---|---|
| **H1 (Hero)** | `clamp(2.25rem, 4.2vw, 3.75rem)` (`36px–60px`) | `700` | `1.12` | `-0.025em` |
| **H2 (Section)** | `clamp(1.75rem, 3vw, 2.5rem)` (`28px–40px`) | `700` | `1.2` | `-0.02em` |
| **H3 (Card / Sub)** | `clamp(1.25rem, 1.8vw, 1.5rem)` (`20px–24px`) | `600` | `1.3` | `-0.01em` |
| **Lead Copy** | `clamp(1.0625rem, 1.25vw, 1.25rem)` (`17px–20px`) | `400` | `1.6` | `0` |
| **Body Default** | `1rem` (`16px`) | `400` | `1.65` | `0` |
| **Small / Meta** | `0.875rem` (`14px` floor — never `5px`!) | `500` | `1.5` | `+0.01em` |

### 4.3 Layout, Spacing, Radii, Shadows & Components
* **Grid & Containers**: Bootstrap 5 container (`max-width: 1280px` desktop), `24px` gutter (`1.5rem`), responsive breakpoints `<576px` (sm), `768px` (md), `992px` (lg), `1200px` (xl).
* **Section Vertical Rhythm**: `clamp(3.5rem, 6vw, 5.5rem)` (`56px–88px`) — clean breathing room without huge empty voids (`instruction.md` Section 7).
* **Radii**: `--vmd-radius-sm: 8px` (inputs/badges), `--vmd-radius-md: 12px` (cards/tables), `--vmd-radius-lg: 16px` (feature panels/modals), `--vmd-radius-pill: 9999px` (buttons/filter chips).
* **Shadows**: Subtle layered elevation (`0 1px 2px rgba(15,23,42,0.05)`, `0 10px 25px -5px rgba(15,23,42,0.08)`), avoiding heavy blurry `81px` neon blobs or tilted 3D CSS `rotateX(10deg)` headings from old `base.css`.
* **Iconography**: **Bootstrap Icons** (`bi-*`) exclusively on public UI & Workspace (`instruction.md` Section 7) — replacing legacy mixed emojis (`🚀🎨📈`) and Themify icon leftovers.

---

## 5. Purposeful Motion & Interaction Specification (`ui_effects.md` Alignment)

> **Rule:** Never copy VRD's `scale(1.1) rotate(2.5deg)` blog wobble or legacy `vmdonline`'s endless `rotateY(-10deg)` floating hero text. Select only **Tier 1** safe defaults and **Tier 2** restrained signature accents that enhance comprehension and respect `prefers-reduced-motion: reduce`.

### Curated Effect Selection
* **Tier 1 (Enabled Sitewide):**
  1. **Crisp Button & Card Elevation**: `150ms–220ms cubic-bezier(0.22, 1, 0.36, 1)` `translateY(-2px)` + arrow icon micro-shift (`bi-arrow-right` shifts `4px` on hover) + active pressed state + disabled loading spinner on form submit.
  2. **Scroll Reveal with Reduced-Motion Fallback**: Subtle `16px` rise + opacity fade via `IntersectionObserver` (`once: true`, zero scroll-jacking, content immediately visible if JS disabled or `prefers-reduced-motion: reduce`).
  3. **Animated Tabs & Sliding Active Indicator**: Used on the `UAE | USA | India` market switcher, `Pricing Currency Switcher`, and `Work Category Filters`.
  4. **Accessible Accordion Panels**: Smooth height transition on Service FAQs using real `<button aria-expanded>` (replacing checkbox hack + VRD's unlabeled buttons).
  5. **Toast & Inline Validation Feedback**: Slide-in toast notifications + zero-layout-shift inline form errors (`ui_checks.md` Section 4 & 8).
  6. **Mobile Off-Canvas Drawer**: Smooth slide transition with focus trap, `Escape` close, and `>= 48px` tap targets.
* **Tier 2 (Selective Brand Character — Desktop Pointer Only):**
  1. **Subtle Cursor Spotlight on Dark Architectural Hero/Workspace Preview**: Soft low-opacity radial glow tracking pointer via `requestAnimationFrame` (`pointer-events: none`, disabled automatically on touch devices & reduced-motion).
  2. **Scroll-Linked Delivery Timeline**: Step numbers illuminate progressively as the user scrolls through VMD's 6-stage Delivery & QA flow.
  3. **Number Counter Roll (Verified Metrics Only)**: Used only on factual project/process telemetry (e.g., SLA targets, delivery weeks) — never fake client counts!
* **Workspace SaaS UX Standards (`ui_checks.md`):**
  - Persistent collapsible desktop sidebar + mobile drawer; command palette (`Ctrl + K`); skeleton loaders + meaningful empty states; debounced table filters (`300ms`); duplicate-submission locks; row bulk selection; destructive-action confirmation modals; custom `404` / `401` / `403` / `500` pages.

---

## 6. Responsive & Pre-Release UI/SEO/QA Acceptance Gate (`ui_checks.md`)

Before shipping any Phase 2 template:
- [ ] **Navigation & Links**: Zero dead buttons (`#` or unlinked `<button>`), clickable logo to `/`, clickable `tel:+919506933715` and `mailto:` links, mobile drawer tested at `375px` & `768px`.
- [ ] **SEO & Metadata**: Optimized favicon (`32x32` / `180x180` PNG/SVG — NOT `14031x9921`!), unique `<title>` and `<meta name="description">` per route, clean canonical URL (`vmdonline.in`), Open Graph `1200x630` image, accurate JSON-LD `Organization` & `Service` schema.
- [ ] **Assets & Performance**: Every photo converted to WebP/AVIF with explicit `width`/`height`, `loading="lazy"` below fold, zero AI-gibberish images, `darkmode.css` 404 removed.
- [ ] **Accessibility**: All images have descriptive `alt` (or `alt=""` if decorative), `<main>` landmark present, contrast `>= 4.5:1`, keyboard tab order verified, forms preserve input on validation error.
- [ ] **Footer & Error Pages**: Dynamic `{% now "Y" %}` copyright year, responsive 4-column layout, working custom `404` page with homepage link.
