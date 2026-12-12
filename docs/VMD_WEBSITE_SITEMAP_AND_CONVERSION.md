# VMD OPERATIONS SOPs, CAMPAIGNS & PROPOSAL STANDARDS
## Commercial Funnels, Agreement Templates & 15 Standard Operating Procedures

**Purpose:** Define the 8 country/buyer acquisition campaigns, international quotation/contract structures, and the 15 mandatory operational SOPs executed inside **VMD Workspace** (covering `docs/instruction.md` Sections 11 & 12).  
*(For Website Sitemap, Conversion Wireframes & UI/UX Design System, see [VMD_UI_UX_DESIGN_SYSTEM.md](file:///e:/Divy/Projects/GitHub/vmd-online/docs/VMD_UI_UX_DESIGN_SYSTEM.md); for Architecture & DB Schema, see [VMD_SYSTEM_ARCHITECTURE.md](file:///e:/Divy/Projects/GitHub/vmd-online/VMD_SYSTEM_ARCHITECTURE.md).)*

---

## 1. Advertising & Outbound Campaign Architecture (8 Dedicated Funnels)

| # | Campaign | Target Audience | Business Problem | Unique VMD Message | Dedicated Landing Route | Primary CTA & Tracking Event |
|---|---|---|---|---|---|---|
| 1 | **UAE Agency Partnerships** | Marketing & branding agency founders in Dubai, Abu Dhabi, Sharjah | Turning down Django/software work or bleeding margin to unreliable freelancers | *Your confidential IIT-led engineering back office (+1.5h IST/GST overlap, strict NDA)* | `/partnerships/white-label/?region=uae` | Request Agency Rate Card (`lead_uae_agency`) |
| 2 | **UAE SME Digital Solutions** | Trading companies, clinics, consulting & service SMEs in UAE | Slow template websites & manual WhatsApp/spreadsheet lead loss | *Executive conversion sites + custom CRM/automation without bloated retainers* | `/uae/` | Get AED Quote (`lead_uae_sme`) |
| 3 | **UAE Real Estate Tech** | Boutique brokerages & interior design studios in Dubai | Generic listing templates failing high-ticket property buyers | *Fast property portals with automated WhatsApp & CRM routing* | `/uae/#real-estate` | Request Property Tech Demo (`lead_uae_realestate`) |
| 4 | **USA Agency Partnerships** | Digital, creative & SEO agencies in NY, TX, FL, CA | High US developer payroll & inconsistent offshore delivery | *Dedicated Python/Django & UI pods aligned to US morning standups under strict NDA* | `/partnerships/white-label/?region=usa` | Book Agency Partner Call (`lead_usa_agency`) |
| 5 | **USA Startup Development** | Pre-seed/seed founders & SaaS builders | Fragile no-code prototypes or high engineering burn | *Production Django + PostgreSQL SaaS MVPs shipped in weekly milestone sprints* | `/solutions/startups/?region=usa` | Scope Your MVP (`lead_usa_startup`) |
| 6 | **USA SME Tech Services** | Service firms, e-commerce brands & B2B consultants | Outdated sites, manual quoting, disconnected APIs | *Modern conversion web apps, API integrations & managed uptime* | `/usa/` | Book Technical Audit (`lead_usa_sme`) |
| 7 | **India EduCore OS** | Private schools, colleges & coaching institutes in India | Fee leakage, manual attendance registers, scattered parent notices | *One student record across Admissions, Fees, Attendance & Parent Portal* | `/india/#educore-os` *(and `/products/educore-os/`)* | Book Live Campus Demo (`lead_in_educore`) |
| 8 | **India Digital Services** | Indian startups, clinics (`CareFlow OS`), manufacturers & SMEs | Need dependable custom engineering & SEO with transparent INR billing | *IIT-led custom Django apps, websites & SEO with GST-compliant invoicing* | `/india/` | Request INR Proposal (`lead_in_digital`) |

*Compliance Rule:* Ethical permission-compliant outreach only; never claim guaranteed ad placements or guaranteed customer revenue.

---

## 2. International Proposal & Contract Templates (Standardization)

Building directly upon VMD's verified existing quotation & agreement patterns (`VMDO/QUO/2025/001`, `VMD& Infy Technix`, `Professional Writers`):

### 2.1 International Quotation & Proposal Template (`VMDO/QUO/YYYY/NNN`)
1. **Header & Validity:** VMD entity details (`UDYAM-UP-71-0027077`), Quotation ID, Issue Date, 15-Day Validity Date, Currency (`AED` / `USD` / `INR`).
2. **Client Problem & Proposed Outcome:** 3-bullet executive summary tying deliverables to commercial goals.
3. **Explicit Scope & Out-of-Scope Table:** Lists exact modules, supported platforms, and explicit exclusions (e.g., Apple Developer `$99/yr` fee, third-party API/SMS usage, post-launch new modules).
4. **Itemized Investment & Milestone Payment Split:**
   - **Standard Web / SME Builds:** `50%` Advance upon initiation + `50%` before final production deployment.
   - **Multi-Month SaaS / Custom Software:** `30%` Kickoff + `40%` Staging/Beta Milestone + `30%` Production Handover.
   - **Monthly Retainers & Dedicated Seats:** `100%` Monthly Advance billed on 1st of service cycle.
5. **Revisions, Content SLA & Warranty:** `3` structured revision rounds included post first preview (out-of-scope structural additions billed via Change Request); client content submission SLA (`10 working days`); `30-day` post-deployment bug warranty.

### 2.2 Master Services Agreement (MSA) & White-Label NDA
- **IP & Source Code Ownership:** All source code, UI assets, and repositories transfer **100% to Client** upon full milestone payment clearance; VMD retains zero unauthorized reuse rights.
- **White-Label Confidentiality & Non-Solicitation Addendum (Agencies):** Strict prohibition on contacting the partner agency's end client directly, zero VMD branding in staging URLs/commits/deliverables, 48-hour estimation turnaround.
- **Governing Law & Jurisdiction:** Configurable block (Indian Laws / UP Courts default for domestic contracts; mutually agreed international arbitration/mediation clause for UAE/USA MSA engagements).

---

## 3. Fifteen Business Operations SOPs (Executed in VMD Workspace)

| # | SOP | Owner | Required Input | Standard Process | Output | Deadline / SLA | Approval Req. | Quality Checklist |
|---|---|---|---|---|---|---|---|---|
| 1 | **Lead Qualification** | Sales Exec | Inbound form / Loom outbound reply | Validate E.164 phone/email, identify country (`AE`/`US`/`IN`), classify ICP & budget, route to country pipeline | Qualified `crm.Lead` + Priority score | `< 2 business hrs` | Sales Mgr for non-standard ICP | Duplicates merged; UTM/source & country tagged; zero missing contact info |
| 2 | **Discovery Calls** | Sales Mgr / Founder | Qualified Lead + quick site/tech audit | Conduct 20–30 min structured discovery (goals, workflows, blockers, budget, launch date); show verified relevant work | `DiscoveryMeeting` summary + `RequirementSpec` | Within `48h` of qualification | Founder for SaaS/Enterprise | Call notes logged in CRM within `2h`; explicit next-step date set |
| 3 | **Proposal Preparation** | Sales Mgr + Tech Lead | `RequirementSpec` + engineering effort estimate | Draft modular scope, exclusions, timeline & currency pricing in `sales.Quotation` | Branded `VMDO/QUO/...` PDF + Portal link | `24–48h` post-discovery | Founder if discount `>10%` or custom terms | Exclusions clear; revision limit (`3`) & warranty (`30d`) stated; currency/tax exact |
| 4 | **Contract Signing** | Sales Mgr | Accepted Quotation | Generate MSA/SOW (or White-Label NDA) + advance invoice (`30%` or `50%`) | Signed `sales.Contract` + Advance Receipt | `< 24h` of quote acceptance | Founder countersignature | Payment confirmed in `finance.Payment` before dev work starts |
| 5 | **Client Onboarding** | Project Mgr | Signed Contract + Cleared Advance | Provision tenant-isolated `Company` portal user, channels & asset-collection checklist | Welcome Pack + Client Portal Credentials | `< 24h` of payment | PM verification | Cross-tenant isolation check passed (`Client` sees own company only) |
| 6 | **Project Kickoff** | Project Mgr + Tech Lead | Client brand/content assets + SOW | Decompose SOW into Milestones & Kanban tasks; assign roles; provision staging URL & weekly sprint sync | Active `Project` schedule + Staging URL | `< 48h` of onboarding | Client confirms milestone dates | Credentials stored via `.env`/vault (never plaintext in chat/git) |
| 7 | **Development** | Tech Lead / Developers | Approved specs + Design tokens | Feature branches, code reviews, `select_related`/index checks, automated tests, weekly staging builds | Tested Staging Releases + PR History | Weekly milestone cadence | Tech Lead PR review | Zero hardcoded secrets; migrations clean; timesheets logged daily |
| 8 | **Quality Assurance** | QA / PM | Completed sprint build | Run `ui_checks.md`, Lighthouse desktop/mobile (`>= 95`), RBAC boundary tests, form/email & link checks | Passed QA Sign-off Report | Before every client demo | PM + Tech Lead | Zero console errors; `375px` mobile clean; `404`/error states tested |
| 9 | **Client Review** | Project Mgr | QA-approved staging release | Present milestone in Client Portal; record consolidated feedback & track `used_revisions` (`1/3`, `2/3`, `3/3`) | Signed `Milestone` approval or Change List | `3–5 business days` client window | Client Admin portal approval | Out-of-scope requests converted into formal Change Order quote |
| 10 | **Delivery & Handover** | Tech Lead + Finance | Final milestone approval + Final payment | Confirm `100%` paid status; deploy to production + HTTPS/TLS + automated backups; transfer repo & admin docs | Live Production System + Handover Pack | `< 48h` of final payment | Finance confirms `100%` paid | Backup restore tested; `/healthz` & `/readyz` HTTP 200; 30-day warranty activated |
| 11 | **Monthly Retainer Mgmt** | PM / Growth Lead | Active `RecurringRetainer` | Plan monthly backlog on Day 1 -> execute weekly -> generate monthly KPI/uptime pack + auto-invoice | Monthly Value Report + Paid Invoice | Report delivered by 3rd business day | PM sign-off | Hours utilized tracked; security patches & backups logged |
| 12 | **Customer Support** | Support Exec | Portal Ticket / WhatsApp | Triage priority (`P1` Urgent to `P4` Low); start SLA clock; resolve or escalate hotfix; collect CSAT | Closed `SupportTicket` + CSAT rating | 1st reply `< 2h` (P1) / `< 12h` (P3) | PM for production code patches | Root cause logged; client confirms resolution |
| 13 | **Renewal & Upselling** | Sales Mgr + PM | Day-25 warranty / Quarter-end metrics | Audit site traffic, uptime & feature adoption; pitch Managed Care, Growth Retainer, or Phase-2 roadmap | Renewal Proposal / Retainer SOW | `14 days` pre-expiry | Sales Mgr | Data-backed recommendations; zero spam |
| 14 | **Employee Performance** | Founder / PM | Timesheets + QA & SLA telemetry | Review billable utilization (`70–80%` target), bug/rework rate, milestone punctuality | Monthly Performance & Capacity Review | Monthly (5th) | Founder | Objective metrics reviewed; skill training plan updated |
| 15 | **Financial Reporting** | Finance Mgr | Invoices, Payments, Expenses | Reconcile Razorpay/Stripe/Wise/Bank payouts idempotently; calculate margin, MRR & AR aging by currency | Monthly P&L & Cashflow Summary | Monthly (7th) | Founder sign-off | Zero unreconciled txns; GST/export ledger archived |
