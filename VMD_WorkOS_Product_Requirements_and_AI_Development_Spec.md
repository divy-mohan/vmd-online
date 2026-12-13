# VMD WorkOS --- Product Requirements & AI Development Specification

**Document type:** Product Requirements Document (PRD) + Functional
Specification\
**Product:** VMD WorkOS\
**Organization:** VMD Online Services (Vedmata Web Designing)\
**Status:** Development blueprint\
**Primary audience:** AI coding agent, product owner, backend/frontend
developers\
**Recommended initial stack:** Next.js + Django REST Framework +
PostgreSQL

------------------------------------------------------------------------

## 1. Product vision

Build **VMD WorkOS**, an internal company operating system for managing
employees, managers, tasks, sales leads, clients, projects, targets,
performance, rankings, onboarding, attendance, incentives and payroll
operations.

It must not be a simple task list or a generic CRM. It must connect the
complete workflow:

1.  Recruit and select a candidate.
2.  Send a secure onboarding invitation.
3.  Collect and verify employee information.
4.  Activate the employee account and assign a role/team/manager.
5.  Assign tasks and monitor progress.
6.  Generate and manage sales leads.
7.  Track prospects through a configurable sales pipeline.
8.  Convert won deals into clients and projects.
9.  Record verified payments and calculate eligible incentives.
10. Measure employee and manager performance.
11. Run payroll review and approval.
12. Give the founder a company-wide view with auditability.

The system should be modular, secure, responsive, easy to extend and
suitable for future departments and international operations.

## 2. Product principles

-   One central source of truth for employees, leads, clients, tasks,
    sales and payments.
-   Role-based access enforced by the backend, not merely by hiding
    frontend controls.
-   Every important change must have a timestamp, actor and audit
    record.
-   Sales performance must be based on verified CRM and payment data,
    not self-reported claims alone.
-   All targets, categories, statuses, score weights and compensation
    rules must be configurable by authorized administrators.
-   Do not hardcode current team size, employee names, salary terms,
    deal thresholds or service categories.
-   Build a modular monolith initially; avoid premature microservices.
-   Make desktop and mobile experiences intentionally different where
    appropriate.
-   Design for narrow mobile screens, including viewport widths below
    350 CSS pixels.

## 3. Users, roles and permissions

Implement permission-based roles. A user may have one or more role
assignments where appropriate, but permissions must be explicit.

### 3.1 Founder / Super Admin

Full organization-level access, including:

-   Organization settings and departments.
-   User and role management.
-   All employees, managers, teams and reporting structures.
-   All tasks and task assignments.
-   All leads, clients, projects and sales records.
-   Targets, scoring rules and leaderboards.
-   Attendance and leave policies.
-   Compensation plans, incentives and payroll approvals.
-   Onboarding and document-verification oversight.
-   Reports, exports and audit logs.
-   Configuration of service categories, lead sources, statuses and
    workflows.

Sensitive bank details and identity documents should be visible only to
specifically authorized HR/accounts/admin roles. Even the founder role
should use audited, purpose-based access where practical.

### 3.2 Sales Manager / Team Leader

Manager access is limited to assigned teams and authorized organization
data.

Responsibilities and capabilities:

-   View assigned employees and team structure.
-   Create, assign, edit and prioritize tasks.
-   Assign tasks to one or multiple employees.
-   Set individual and team targets.
-   Review task submissions and approve/reject where required.
-   View team leads, clients, follow-ups and sales pipeline.
-   Reassign leads within authorized scope.
-   Assist with negotiations and deal closure.
-   Monitor calls, activity, follow-ups and conversion metrics where
    such activity is recorded.
-   Review team performance and rankings.
-   Submit daily/weekly/monthly reports.
-   Review leave requests and attendance exceptions if granted
    permission.
-   Recommend incentive or payroll adjustments, but not approve their
    own pay.
-   Escalate risks and blockers to the founder.

Managers must not automatically see employee bank account numbers, UPI
IDs, identity documents or confidential payroll data.

### 3.3 Sales Executive / Employee

Employees can:

-   View and update their own profile, within permitted fields.
-   View assigned tasks and acknowledge them.
-   Update task progress, add comments and upload evidence.
-   Submit work for review.
-   Create leads and manage leads assigned to them.
-   Add client interaction notes and schedule follow-ups.
-   View their own clients, sales, targets and performance.
-   Submit daily work reports.
-   Request leave and view attendance.
-   View their own approved salary statements and incentive summaries.
-   Raise a question or issue with their manager.

Employees must not change verified payments, approved deal values,
another employee's leads, performance weights or their own payroll
records.

### 3.4 HR / Accounts (optional role)

Use a separately permissioned role for:

-   Candidate onboarding.
-   Employee record verification.
-   Document review.
-   Bank/payment-detail verification.
-   Attendance and leave administration.
-   Payroll preparation.
-   Salary statements and payment-status recording.
-   Employee status changes.

HR and Accounts permissions should be separable. A person who verifies
onboarding need not automatically have payroll approval rights.

### 3.5 Client portal (future phase)

External clients may later receive a separate, restricted portal to:

-   View only their own projects.
-   Submit requirements and files.
-   View approved project milestones.
-   Raise support requests.
-   Review deliverables and provide approvals.
-   View their own invoices and payment history.

Clients must never see internal sales notes, employee tasks, commission
details, other clients or internal financial reports.

------------------------------------------------------------------------

## 4. Main application navigation

Build navigation based on role and screen size.

### 4.1 Main modules

1.  Dashboard
2.  Employees & Teams
3.  Recruitment
4.  Employee Onboarding
5.  Task Management
6.  Sales CRM
7.  Leads
8.  Clients
9.  Projects
10. Follow-ups
11. Targets & Performance
12. Leaderboard & Rankings
13. Attendance
14. Leave Management
15. Salary & Incentives
16. Payroll
17. Notifications
18. Reports & Analytics
19. Documents
20. Audit Logs
21. Organization Settings

Do not show modules a user cannot access. Navigation labels, categories
and module availability should be configurable where sensible.

## 5. Founder / Super Admin dashboard

Create an executive control dashboard with date-range filters and
drill-down navigation.

### 5.1 Organization overview

Show:

-   Total active employees.
-   Total managers.
-   Total active teams.
-   Total open tasks.
-   Overdue tasks.
-   Total leads.
-   Qualified leads.
-   Active clients.
-   Confirmed deals.
-   Revenue collected.
-   Pending client payments.
-   Payroll pending approval.

### 5.2 Sales overview

Show:

-   Today, week and month sales.
-   Revenue by employee.
-   Revenue by manager/team.
-   Revenue by service category.
-   Leads by source.
-   Pipeline value by stage.
-   Conversion rate.
-   Won/lost deals.
-   Follow-ups due and overdue.

### 5.3 Workforce overview

Show:

-   Employee activity.
-   Attendance and leave summary.
-   Task completion and overdue rates.
-   Employees below target.
-   Top performers.
-   Manager/team performance.
-   New joiners and pending onboarding.

Every dashboard metric should open the underlying filtered records.
Avoid decorative charts that cannot be inspected.

## 6. Manager dashboard and operations

### 6.1 Team overview

-   Assigned employees.
-   Employee status and availability.
-   Individual targets and achievement.
-   Task workload.
-   Overdue work.
-   Leads and pipeline by employee.
-   Team revenue and deal count.
-   Follow-ups due.
-   Performance and ranking.

### 6.2 Task creation

Task fields:

-   Task title (required).
-   Description and expected outcome.
-   Task category.
-   Priority: Low, Medium, High, Urgent.
-   Assigned employee(s).
-   Start date/time.
-   Due date/time.
-   Estimated effort (optional).
-   Related lead/client/project (optional).
-   Attachments.
-   Checklist/subtasks (optional).
-   Review required: yes/no.
-   Recurrence (optional, later phase).

Task categories should be configurable. Initial examples: Sales,
Calling, Lead Research, Follow-up, Proposal, Client Meeting, Reporting,
Training, Internal Operations and Other.

### 6.3 Task lifecycle

Recommended statuses:

1.  Draft
2.  Assigned
3.  Accepted
4.  In Progress
5.  On Hold
6.  Submitted for Review
7.  Changes Requested
8.  Approved
9.  Completed
10. Cancelled

Rules:

-   Record every status transition.
-   Require a reason when putting a task on hold, rejecting work or
    cancelling.
-   Employees can submit completion evidence.
-   Manager review is mandatory only for tasks configured to require it.
-   Preserve task comments and history.
-   Do not allow deletion of tasks that have activity; archive/cancel
    them instead.
-   Overdue status should be calculated from due date and completion
    state, not manually selected.
-   Support bulk assignment and bulk actions with confirmation.
-   Allow a manager to assign one task to multiple employees while
    tracking each assignee's acknowledgement and contribution
    separately.

### 6.4 Task follow-up

Each task should support:

-   Reminder date/time.
-   Reminder recipient(s).
-   Follow-up notes.
-   Blocker reason.
-   Next action.
-   Escalation.
-   Complete activity history.

### 6.5 Manager reporting

Daily, weekly and monthly reports should include:

-   Team attendance summary.
-   Calls/outreach recorded.
-   New leads.
-   Follow-ups completed and missed.
-   Meetings booked.
-   Proposals sent.
-   Deals won/lost.
-   Verified revenue.
-   Task completion and overdue count.
-   Blockers and action plan.

Do not assume a call count is proof of meaningful work. Provide
configurable activity tracking and evaluate quality/conversion as well
as volume.

------------------------------------------------------------------------

## 7. Sales CRM

### 7.1 Lead creation

Provide an "Add Lead" action with these fields:

-   Business/client name (required).
-   Contact person.
-   Phone number.
-   Email.
-   Website (optional).
-   Business type/industry.
-   City, state, country.
-   Lead source.
-   Interested service/category.
-   Requirement summary.
-   Estimated budget and currency.
-   Estimated deal value and currency.
-   Assigned employee.
-   Assigned manager/team.
-   Priority.
-   Next follow-up date/time.
-   Notes.
-   Attachments.

Lead sources should be configurable. Initial examples: Website,
Referral, LinkedIn, Google, Cold Call, WhatsApp, Email, Social Media,
Advertisement, Other.

### 7.2 Service categories

Start with configurable categories such as:

-   Website Development.
-   E-commerce Development.
-   Custom Software.
-   SaaS Development.
-   Android / Mobile Application Development.
-   SEO.
-   Digital Marketing.
-   Maintenance & Support.
-   Other.

Allow authorized users to create, edit, reorder, deactivate and add
subcategories. A lead can be interested in multiple services. Do not
hardcode this list into business logic.

### 7.3 Sales pipeline

Suggested default stages:

1.  New Lead
2.  Contacted
3.  Interested
4.  Requirement Collected
5.  Proposal Sent
6.  Negotiation
7.  Won
8.  Lost
9.  On Hold

The pipeline must be configurable by an authorized admin. Store stage
history and transition timestamps.

Rules:

-   Require a reason for Lost and On Hold.
-   Require proposal details where relevant.
-   Require deal amount, service scope and documented customer
    acceptance before Won.
-   Require payment evidence or a verified payment record before
    counting a deal as paid/commission-eligible, according to the
    compensation policy.
-   Do not equate "Won" with "payment received"; maintain separate deal
    and payment states.
-   Support reopening a lead with an audit trail.
-   Track lead source, owner, team and reassignment history.

### 7.4 Lead ownership and duplicate detection

-   Each lead has one primary owner at a time.
-   Managers may reassign within their permitted scope.
-   Admin can override with an audit record.
-   Detect likely duplicates using normalized phone/email and business
    name.
-   Warn before creating a duplicate; allow authorized merge.
-   Preserve original owner, reassignment history and activity.
-   Prevent duplicate deal counting across merged records.

### 7.5 Lead/client activity timeline

For every lead, store:

-   Calls and communication notes.
-   Meetings.
-   Emails/WhatsApp notes or integration events.
-   Requirement updates.
-   Proposal versions.
-   Stage changes.
-   Follow-ups.
-   Ownership changes.
-   Deal and payment events.
-   Attachments.

Example activity note:

"Called client. Interested in an e-commerce website. Indicative budget
₹75,000. Requested another call tomorrow."

### 7.6 Follow-up management

-   Follow-up date and time.
-   Assigned owner.
-   Follow-up type.
-   Notes and outcome.
-   Next action.
-   Reminder.
-   Overdue indicator.
-   Complete history.

Provide a "Today's Follow-ups" view and an overdue queue.

------------------------------------------------------------------------

## 8. Client and project management

### 8.1 Convert lead to client

When a lead is marked Won and the required acceptance checks pass:

-   Create or link a client record.
-   Preserve lead history.
-   Create a deal/order record.
-   Record service scope, amount, currency and payment terms.
-   Trigger project handover.
-   Notify authorized delivery staff.

Do not create duplicate client records if the client already exists.

### 8.2 Client profile

Store:

-   Legal/business name.
-   Primary and additional contacts.
-   Contact details.
-   Billing address and country.
-   Services purchased.
-   Assigned sales owner.
-   Related deals and projects.
-   Invoices and payment records.
-   Support history.
-   Approved documents.
-   Activity timeline.

### 8.3 Project workflow

Suggested project statuses:

1.  Handover Pending
2.  Requirements Pending
3.  Ready to Start
4.  In Progress
5.  Client Review
6.  Changes Requested
7.  Completed
8.  On Hold
9.  Cancelled

Projects should support milestones, assigned internal team, due dates,
files, comments and client-approved updates.

Keep internal delivery tasks separate from client-visible milestones.

------------------------------------------------------------------------

## 9. Employee dashboard

Each employee should have a personal workspace showing:

-   My Tasks.
-   Tasks due today.
-   Overdue tasks.
-   My Leads.
-   My Clients.
-   Today's Follow-ups.
-   My Deals.
-   Verified Revenue.
-   Monthly Target and Achievement.
-   My Rank.
-   Attendance.
-   Leave balance/status.
-   Incentives.
-   Salary statements.
-   Notifications.
-   Daily Work Report.

Employee actions:

-   Accept or acknowledge tasks.
-   Update task status.
-   Add comments and blockers.
-   Upload completion evidence.
-   Submit work for review.
-   Add leads.
-   Update assigned lead/client records.
-   Add interaction notes.
-   Schedule follow-ups.
-   Submit daily reports.
-   Request leave.
-   View own approved records and raise corrections.

------------------------------------------------------------------------

## 10. Targets, performance and rankings

### 10.1 Configurable scoring

Implement a configurable 100-point score. Example starting weights:

  Metric                       Example weight
  -------------------------- ----------------
  Confirmed eligible deals                 30
  Verified revenue                         25
  Lead conversion                          15
  Task completion                          10
  Follow-up discipline                     10
  Reporting and attendance                 10
  **Total**                           **100**

These are example defaults, not immutable policy. Admin can configure
weights, target values, caps, exclusions and effective dates.

### 10.2 Scoring rules

-   Calculate from verified system records.
-   Do not let employees edit scores.
-   Avoid double counting a deal or payment.
-   Use transparent formulas and show a score breakdown.
-   Define treatment of refunds, cancellations, split credit and
    reassigned leads.
-   Do not reward meaningless call volume.
-   Allow authorized admin correction only with reason and audit log.
-   Keep historical score snapshots so changing future weights does not
    silently rewrite old rankings.

### 10.3 Leaderboards

Provide:

-   Daily top performer.
-   Weekly top performer.
-   Monthly top performer.
-   Highest verified revenue.
-   Highest eligible deal count.
-   Best conversion rate.
-   Best follow-up discipline.
-   Best manager/team.

Allow filters by period, team, department and role. Respect privacy
settings and avoid publicly exposing sensitive employee information.

### 10.4 Manager score

Manager score should use team-level outcomes, such as:

-   Team target achievement.
-   Team verified revenue.
-   Team conversion.
-   Task completion and overdue rate.
-   Employee development/training.
-   Reporting quality.
-   Team retention/continuity, where appropriate and fairly measured.

Do not rank managers only by raw deal count.

------------------------------------------------------------------------

## 11. Recruitment and employee onboarding

### 11.1 Recruitment status

Suggested candidate statuses:

-   Applied
-   Screening
-   Interview Scheduled
-   Interviewed
-   Selected
-   Offer Sent
-   Offer Accepted
-   Onboarding Pending
-   Joined
-   Rejected
-   Withdrawn

Only authorized HR/admin users can move a candidate to Selected or
initiate onboarding.

### 11.2 Onboarding invitation flow

1.  HR/admin marks candidate Selected.
2.  System creates a unique, expiring, single-use onboarding link.
3.  Candidate receives the link by email or another configured channel.
4.  Candidate fills required sections and uploads documents.
5.  Candidate reviews privacy notice and gives required consent.
6.  Candidate submits the form.
7.  HR reviews and requests corrections or verifies it.
8.  Authorized management approves employment details.
9.  System creates employee account and Employee ID.
10. Assign department, role, team, manager, joining date and access.
11. Send account activation instructions.

Do not activate an employee solely because a form was submitted.

### 11.3 Onboarding form sections

**A. Personal details**

-   Full legal name.
-   Preferred name (optional).
-   Date of birth, only if required.
-   Personal email.
-   Mobile number.
-   Current address.
-   Permanent address (if needed).
-   Emergency contact name, relationship and phone.

**B. Employment details**

-   Employee ID (generated by system).
-   Designation.
-   Department.
-   Team.
-   Reporting manager.
-   Employment type.
-   Work location/country.
-   Joining date.
-   Approved salary structure.
-   Currency.
-   Probation/contract details, if applicable.

Employment and compensation terms should be populated from the approved
offer wherever possible, rather than allowing the candidate to set them.

**C. Salary payment details**

Support country-aware payment details.

For India:

-   Payment preference: Bank Transfer (primary) or UPI (optional,
    subject to company policy).
-   Account holder name.
-   Bank name (optional).
-   Account number.
-   Confirm account number.
-   IFSC code.
-   UPI ID (optional).
-   Supporting bank proof (only if required).

For international employees:

-   Country.
-   Account holder name.
-   Bank name.
-   Account number/IBAN as applicable.
-   SWIFT/BIC or local routing details as applicable.
-   Payment currency.
-   Other country-specific fields only when needed.

Important:

-   Never collect UPI PIN, OTP, card PIN, banking password or
    internet-banking credentials.
-   Do not assume UPI is suitable for every salary payment.
-   Validate IFSC/UPI formats where possible, but do not treat format
    validation as ownership verification.
-   Mask account details in normal views.
-   Encrypt sensitive data at rest and in transit.
-   Restrict access to authorized HR/accounts personnel.
-   Log every sensitive-data view, edit and export.
-   Use secure private document storage and short-lived access links.
-   Define retention/deletion periods and obtain appropriate consent.
-   Do not expose bank details to sales managers by default.

**D. Documents**

Collect only what is necessary and legally appropriate:

-   Photograph.
-   Resume.
-   Offer letter.
-   Signed employment agreement.
-   Identity/address documents where necessary.
-   Education certificates if required for the role.
-   Bank proof if required.

Support document status: Not Uploaded, Uploaded, Under Review, Verified,
Rejected, Resubmission Required.

### 11.4 Onboarding form UX

-   Multi-step form with clear progress.
-   Save draft and resume later.
-   Mobile-friendly inputs.
-   Clear validation messages.
-   Upload progress and file restrictions.
-   Review-before-submit page.
-   Submission receipt/reference.
-   Correction-request workflow.
-   No sensitive values in URLs, analytics events or application logs.

------------------------------------------------------------------------

## 12. Attendance and leave

Attendance module should support:

-   Daily attendance records.
-   Configurable work schedule and time zone.
-   Check-in/check-out where policy requires.
-   Manual correction request.
-   Manager review.
-   Leave types and balances.
-   Leave application.
-   Approval/rejection with reason.
-   Holidays and weekly offs.
-   Attendance reports.

Do not implement invasive location tracking or screenshots by default.
Any monitoring must be proportionate, transparent, legally reviewed and
explicitly configured.

------------------------------------------------------------------------

## 13. Compensation, incentives and payroll

### 13.1 Compensation plans

Compensation must be configurable by role, employee, effective date and
currency.

Historical discussion examples for initial configuration only:

**Sales Executive proposal**

-   Conditional monthly base payout: ₹20,000.
-   Minimum qualifying confirmed deals: 3.
-   Monthly target: 5 deals.
-   Additional incentives according to an approved slab.

**Sales Manager proposal**

-   Fixed component discussed: ₹15,000.
-   Performance-linked component discussed: ₹5,000.
-   Maximum proposed monthly amount: ₹20,000.
-   A separate earlier discussion referenced a 15% commission proposal
    for a named manager; do not combine these proposals without explicit
    approval.

These are historical proposals, not automatically approved employment
terms. Store actual signed terms per employee.

### 13.2 Payroll workflow

1.  Payroll period opens.
2.  Attendance and eligible sales records are gathered.
3.  Manager reviews team sales and incentive eligibility.
4.  HR/accounts prepares payroll.
5.  System calculates proposed gross pay, incentives and lawful
    deductions.
6.  Authorized approver reviews and approves.
7.  Payment is made through the company's chosen banking process.
8.  Payment reference and date are recorded.
9.  Employee receives a salary statement.
10. Payroll period is locked, with correction workflow and audit trail.

The portal should record payments; do not assume it can initiate bank
transfers unless a separately approved payment integration is
implemented.

### 13.3 Payroll safety and legal rules

-   Never automatically withhold legally required wages due to target
    failure.
-   Do not invent deductions.
-   Make compensation policies transparent and approved.
-   Define treatment of refunds, cancellations, partial payments, split
    sales and reassignment.
-   Keep payroll preparation, approval and payment recording separated
    where possible.
-   Support country-specific currency, tax and payroll rules.
-   Obtain professional review of employment and payroll policy before
    production use.

------------------------------------------------------------------------

## 14. Notifications and communication

Create an in-app notification centre with unread/read states and
history.

Events:

-   Task assigned.
-   Task accepted.
-   Task due soon.
-   Task overdue.
-   Task submitted for review.
-   Task approved or changes requested.
-   New lead assigned.
-   Lead reassigned.
-   Follow-up due.
-   Deal marked Won or Lost.
-   Payment verified.
-   New employee onboarded.
-   Leave request submitted or decided.
-   Payroll approved.
-   Company announcement published.

Support email and WhatsApp integrations as optional adapters. Keep
provider credentials server-side. Do not send sensitive bank or identity
details in notification messages.

------------------------------------------------------------------------

## 15. Reports and exports

Provide filters by date, team, manager, employee, service category, lead
source, status and currency.

Reports:

-   Lead generation.
-   Sales pipeline.
-   Won/lost deals.
-   Revenue collected.
-   Outstanding client payments.
-   Employee performance.
-   Manager/team performance.
-   Task completion.
-   Overdue tasks.
-   Follow-up performance.
-   Attendance and leave.
-   Incentives.
-   Payroll summary.
-   Onboarding status.
-   Project status.

Support CSV/XLSX/PDF export where appropriate. Restrict exports of
sensitive personal, financial and identity data. Log sensitive exports.

------------------------------------------------------------------------

## 16. Audit logs and data integrity

Create append-only or tamper-evident audit records for sensitive and
important events.

Audit fields:

-   Actor/user ID.
-   Action.
-   Entity type and entity ID.
-   Timestamp.
-   Previous value and new value where appropriate.
-   Reason/comment.
-   IP/device metadata only as justified by security policy.

Audit at least:

-   Login/security events.
-   Role and permission changes.
-   Employee activation/deactivation.
-   Bank detail view/edit.
-   Compensation changes.
-   Payroll creation/approval.
-   Lead owner changes.
-   Deal value/status changes.
-   Payment verification.
-   Task status and approval changes.
-   Score/ranking adjustments.
-   Data exports.

Never store passwords, OTPs, full bank details or secret tokens in logs.

------------------------------------------------------------------------

## 17. UI/UX design system

### 17.1 Visual direction

Build a professional, minimal, premium B2B SaaS interface.

-   Clean typography.
-   Clear visual hierarchy.
-   Restrained color palette.
-   Consistent spacing and alignment.
-   Subtle transitions only.
-   Strong information density without clutter.
-   Accessible contrast and keyboard navigation.
-   Avoid generic, oversized dashboard cards.
-   Avoid unnecessary gradients, decorative illustrations and excessive
    rounded containers.
-   Use a consistent icon library such as Lucide.
-   Support light and dark themes if feasible.
-   Use real data states, empty states, loading states and error states.

### 17.2 Desktop layout

-   Collapsible left sidebar.
-   Compact top bar with search, notifications and profile.
-   Main content with clear page title and primary actions.
-   Dense but readable KPI summaries.
-   Tables with sorting, filtering, pagination and column controls.
-   Kanban boards for tasks and sales pipeline.
-   Detail drawers or pages for records.
-   Avoid excessive nested cards.

### 17.3 Critical mobile requirement: screens below 350px wide

**This requirement is mandatory. Do not treat mobile as a desktop page
squeezed into a narrow viewport.**

The interface must be deliberately compact and information-dense on
screens with CSS viewport widths below 350px (for example, 320px and
344px).

#### Non-negotiable layout rules

1.  Do not make every item a full-width card.
2.  Do not let a card stretch horizontally or vertically merely because
    its parent has available space.
3.  A card should size to its content, subject to a sensible maximum
    width.
4.  Short text and small data should use compact components, not
    oversized containers.
5.  Place related small items side by side in horizontal rows or compact
    grids.
6.  Use two-column layouts wherever content remains readable at the
    target width.
7.  Use three compact columns only for very short metrics, icons or
    numbers.
8.  Avoid large vertical padding and oversized gaps.
9.  Avoid fixed-height cards that create empty space.
10. Avoid horizontal page scrolling.
11. Avoid making the entire page a stack of giant full-width cards.
12. Do not reduce text below accessible/readable sizes just to fit more
    content.
13. Use wrapping, truncation with accessible full text, or detail views
    when content is long.
14. Keep primary actions reachable without excessive scrolling.
15. Use compact bottom navigation or a compact menu on mobile.
16. Tables should transform into compact row summaries or horizontally
    scroll only within a clearly bounded table region when absolutely
    necessary. The page itself must not overflow horizontally.
17. Forms should use full-width fields only where the field needs it;
    short fields can share a row.
18. Use compact chips/badges for statuses.
19. Prefer inline sections, dividers and compact list rows over nested
    cards.
20. Keep touch targets comfortably usable even when the visual control
    is compact.

#### Mobile layout examples

For a 320px viewport, after safe-area and page padding, the usable
content width may be around 288px. Design to this constraint rather than
assuming 375px or 430px.

**Good: compact KPI grid**

``` text
┌──────────────────────────────┐
│ Good afternoon               │
│ Sales overview               │
├──────────────┬───────────────┤
│ Leads        │ Deals         │
│ 128          │ 12            │
├──────────────┼───────────────┤
│ Revenue      │ Follow-ups    │
│ ₹84,000      │ 08            │
└──────────────┴───────────────┘
```

**Good: compact task rows**

``` text
┌──────────────────────────────┐
│ Today's tasks          View  │
│                              │
│ ○ Call ABC Technologies      │
│   Due 11:30 · High           │
│ ──────────────────────────── │
│ ○ Send proposal              │
│   Due 2:00 · Medium          │
└──────────────────────────────┘
```

**Avoid: oversized stacked cards**

``` text
┌──────────────────────────────┐
│                              │
│        HUGE EMPTY CARD       │
│                              │
│          Leads: 128          │
│                              │
└──────────────────────────────┘

┌──────────────────────────────┐
│                              │
│        HUGE EMPTY CARD       │
│                              │
│          Deals: 12           │
│                              │
└──────────────────────────────┘
```

#### Responsive behavior by width

-   **Below 350px:** Compact 2-column KPI grid; minimal padding; short
    labels; compact rows; avoid multi-column text-heavy cards; use
    progressive disclosure for detailed information.
-   **350--430px:** Two-column KPI grid; compact lists; forms may use
    two columns for short fields.
-   **431--767px:** Two-column or adaptive grids; collapsible
    navigation; compact tables/cards.
-   **768--1023px:** Tablet layout; collapsible sidebar; responsive
    tables.
-   **1024px and above:** Full desktop dashboard with sidebar and
    multi-column content.

#### Component sizing rules

Use content-driven sizing:

-   No arbitrary `height: 180px` KPI cards.
-   Avoid `min-height` unless needed for a specific interaction.
-   Prefer `height: auto`.
-   Use `min-width: 0` on flex/grid children to prevent overflow.
-   Use CSS grid with responsive `minmax()` only where it does not force
    oversized columns.
-   Use `clamp()` carefully for typography and spacing.
-   Avoid `white-space: nowrap` for long text except where truncation is
    intentional.
-   Use `overflow-wrap: anywhere` for long emails/identifiers.
-   Use `text-overflow: ellipsis` only when the full content is
    available through an accessible detail view or tooltip.
-   Keep page gutters compact, typically 10--12px on very narrow
    screens.
-   Keep vertical gaps compact, typically 8--12px for related content.
-   Keep touch targets approximately 40--44px even if the visual icon
    itself is smaller.

#### Mobile navigation

Preferred options:

-   Compact bottom navigation for the most-used destinations (Dashboard,
    Tasks, CRM, Follow-ups, Profile).
-   "More" menu for secondary modules.
-   Manager and founder views may use a compact drawer.
-   Do not put every module in a permanently visible horizontal
    navigation bar.

#### Mobile acceptance tests

Test at exact viewport widths:

-   320px
-   344px
-   350px
-   375px
-   390px
-   430px

At each width verify:

-   No body-level horizontal scroll.
-   No clipped primary actions.
-   No oversized empty cards.
-   KPI groups use available width efficiently.
-   Text remains readable.
-   Forms are usable.
-   Modals and drawers fit the viewport.
-   Tables have a deliberate compact or contained-scroll behavior.
-   Bottom navigation does not cover content.
-   Long names, emails and client names do not break the layout.

Use browser/device testing and automated visual regression where
possible. The 320px viewport is a release-blocking test.

------------------------------------------------------------------------

## 18. Recommended technical architecture

### 18.1 Stack

**Frontend** - Next.js. - TypeScript. - Responsive CSS or a consistent
component system. - Accessible component primitives. - React Query or an
equivalent server-state solution. - Form validation with schema-based
validation.

**Backend** - Python. - Django. - Django REST Framework. - Modular
monolith architecture. - Server-side permission enforcement.

**Database** - PostgreSQL. - Proper foreign keys, unique constraints and
indexes. - Transactions for deal conversion, payment verification and
payroll approval.

**Background jobs** - Redis. - Celery. - Scheduled reminders and report
generation.

**File storage** - Private S3-compatible object storage. - Signed,
expiring URLs. - File type/size validation and malware scanning where
available.

**Deployment** - Linux VPS. - Nginx. - Gunicorn. - HTTPS. - Managed
secrets/environment variables. - Automated backups and restore tests.

### 18.2 Django app structure

``` text
vmd_workos/
├── accounts/
├── organization/
├── permissions/
├── employees/
├── recruitment/
├── onboarding/
├── departments/
├── teams/
├── tasks/
├── crm/
├── leads/
├── clients/
├── projects/
├── followups/
├── targets/
├── performance/
├── leaderboard/
├── attendance/
├── leave_management/
├── payroll/
├── incentives/
├── notifications/
├── documents/
├── reports/
├── audit_logs/
└── config/
```

### 18.3 Suggested domain entities

At minimum, plan entities/models for:

-   Organization
-   Department
-   Team
-   User
-   Role
-   Permission
-   EmployeeProfile
-   EmploymentRecord
-   Candidate
-   OnboardingInvitation
-   OnboardingSubmission
-   EmployeeDocument
-   PaymentMethod
-   CompensationPlan
-   Task
-   TaskAssignee
-   TaskComment
-   TaskAttachment
-   TaskStatusHistory
-   Lead
-   LeadOwnerHistory
-   LeadActivity
-   LeadStageHistory
-   ServiceCategory
-   LeadServiceInterest
-   FollowUp
-   Client
-   Contact
-   Deal
-   DealService
-   Payment
-   Invoice
-   Project
-   ProjectMilestone
-   Target
-   PerformanceRule
-   PerformanceSnapshot
-   LeaderboardSnapshot
-   AttendanceRecord
-   LeaveRequest
-   PayrollPeriod
-   PayrollEntry
-   IncentiveEntry
-   SalaryStatement
-   Notification
-   Announcement
-   AuditLog

This is a domain checklist, not a mandate to create every model before
validating workflows. Normalize relationships and avoid duplicate
sources of truth.

### 18.4 Architecture rules

-   Use UUIDs or non-guessable public identifiers for externally exposed
    records.
-   Use organization/team scoping on all relevant queries.
-   Use database constraints for important invariants.
-   Use transactions for multi-step operations.
-   Keep business logic out of frontend components.
-   Keep sensitive fields out of normal serializers.
-   Use separate serializers for public, employee, manager and HR/admin
    views.
-   Add pagination, filtering and search to list endpoints.
-   Add idempotency protection to payment verification and deal
    conversion.
-   Do not trust client-supplied employee IDs, role IDs, score values or
    payroll amounts.
-   Use server-side authorization on every read/write endpoint.
-   Version APIs where needed.
-   Write automated tests for permissions and financial workflows.

------------------------------------------------------------------------

## 19. Suggested API areas

Use REST endpoints grouped by domain. Examples:

``` text
/api/auth/
/api/organization/
/api/employees/
/api/teams/
/api/recruitment/
/api/onboarding/
/api/tasks/
/api/leads/
/api/clients/
/api/deals/
/api/payments/
/api/projects/
/api/followups/
/api/targets/
/api/performance/
/api/leaderboard/
/api/attendance/
/api/leave/
/api/payroll/
/api/incentives/
/api/notifications/
/api/reports/
/api/audit-logs/
```

Exact endpoint methods, request schemas and response contracts should be
documented during implementation. Enforce permission checks on every
endpoint.

------------------------------------------------------------------------

## 20. Implementation roadmap

Build in phases, but establish the core data model and permissions
correctly from the beginning.

### Phase 0 --- Discovery and design

-   Confirm departments and roles.
-   Confirm actual employment and compensation policies.
-   Confirm task and sales workflows.
-   Define permissions matrix.
-   Define data model and API contracts.
-   Create responsive design system.
-   Create mobile prototypes at 320px and 344px.

### Phase 1 --- Core portal

-   Authentication.
-   Organization, departments and teams.
-   Role/permission system.
-   Employee profiles.
-   Founder, manager and employee dashboards.
-   Task creation, assignment, status and review.
-   Notifications and audit logs.

### Phase 2 --- CRM

-   Lead creation.
-   Service categories.
-   Lead assignment.
-   Pipeline.
-   Activity history.
-   Follow-ups.
-   Duplicate detection.
-   Deal conversion.
-   Verified payment records.

### Phase 3 --- Performance

-   Targets.
-   Configurable score rules.
-   Employee and manager scorecards.
-   Leaderboards.
-   Historical snapshots.
-   Incentive eligibility calculations.

### Phase 4 --- Recruitment and onboarding

-   Candidate pipeline.
-   Selected-candidate onboarding link.
-   Multi-step form.
-   Document verification.
-   Secure bank/UPI information.
-   Employee account activation.

### Phase 5 --- Attendance and payroll

-   Attendance.
-   Leave.
-   Compensation plans.
-   Incentives.
-   Payroll preparation and approvals.
-   Salary statements.
-   Payment recording.

### Phase 6 --- Projects and client portal

-   Sales handover.
-   Project management.
-   Client-facing milestones.
-   Client portal.
-   Support requests and approvals.

### Phase 7 --- Automation and optimization

-   WhatsApp/email integrations.
-   Advanced reports.
-   Scheduled summaries.
-   More granular permissions.
-   Performance optimization.
-   Additional departments and countries.

------------------------------------------------------------------------

## 21. Non-functional requirements

### Security

-   HTTPS everywhere.
-   Secure password hashing.
-   MFA for privileged roles.
-   CSRF protection where applicable.
-   Rate limiting.
-   Secure session management.
-   Input validation and output encoding.
-   Private file storage.
-   Encryption of sensitive data.
-   Least-privilege access.
-   Audit trails.
-   Backup and recovery plan.

### Reliability

-   Database backups.
-   Tested restore procedure.
-   Error monitoring.
-   Structured application logs.
-   Background-job retry policy.
-   Idempotent financial actions.
-   Graceful handling of failed notifications.

### Performance

-   Pagination for large lists.
-   Indexed search fields.
-   Avoid N+1 queries.
-   Cache only where safe.
-   Lazy-load large reports.
-   Optimize mobile payloads and images.
-   Do not load every dashboard record at once.

### Accessibility

-   Keyboard navigation.
-   Accessible labels.
-   Readable contrast.
-   Visible focus states.
-   Screen-reader-friendly controls.
-   Touch-friendly interactions.

------------------------------------------------------------------------

## 22. Required development deliverables

The AI coding agent must produce:

1.  Product architecture and assumptions document.
2.  Role-permission matrix.
3.  Database ER diagram.
4.  Django models and migrations.
5.  Backend APIs and API documentation.
6.  Authentication and authorization.
7.  Next.js frontend.
8.  Founder dashboard.
9.  Manager dashboard.
10. Employee dashboard.
11. Task management.
12. Sales CRM.
13. Client and project workflows.
14. Performance and leaderboard.
15. Recruitment and onboarding.
16. Attendance and leave.
17. Payroll and incentive workflows.
18. Notifications.
19. Audit logging.
20. Automated tests.
21. Responsive UI tests at 320px and 344px.
22. Deployment documentation.
23. Environment-variable example file.
24. Backup and restore documentation.
25. User/administrator operating guide.

Do not generate a superficial static dashboard and call the product
complete. Every visible action must connect to a real workflow, API and
persistent database record, or be explicitly marked as a future feature.

------------------------------------------------------------------------

## 23. Definition of done / acceptance criteria

The first production-ready internal release is acceptable only when:

-   Founder can create teams, managers and employees.
-   Managers can access only their authorized teams.
-   Managers can create and assign tasks.
-   Employees can update tasks and submit evidence.
-   Managers can review tasks and request corrections.
-   Employees can create leads and record follow-ups.
-   Managers can view and reassign authorized leads.
-   Lead stage and ownership history is preserved.
-   Won deals can be converted into clients without duplicate records.
-   Payments are recorded and verified separately from deal status.
-   Targets and score weights are configurable.
-   Employee and manager scorecards can be explained.
-   Candidate onboarding links are secure and expiring.
-   HR can review onboarding submissions.
-   Sensitive bank data is masked and access-controlled.
-   Payroll requires authorized approval.
-   Important changes are audit logged.
-   Dashboard figures reconcile with underlying records.
-   There are no critical authorization or data-leak vulnerabilities.
-   The application works at 320px viewport width without body-level
    horizontal scrolling.
-   Mobile cards remain compact and content-driven rather than
    stretching to fill empty space.
-   All primary actions work on mobile and desktop.

------------------------------------------------------------------------

## 24. Instructions to the AI coding agent

Treat this document as the product requirements baseline.

Before writing large amounts of code:

1.  Inspect the existing repository and identify the current framework,
    structure, conventions and reusable components.
2.  Do not overwrite existing working code without understanding it.
3.  Produce an implementation plan and identify missing business
    decisions.
4.  Create the ER diagram and role-permission matrix.
5.  Design the mobile-first component system and validate it at 320px.
6.  Implement one end-to-end vertical workflow at a time.
7.  Build and test backend permissions before connecting sensitive
    frontend screens.
8.  Use realistic seed/demo data, clearly separated from production
    records.
9.  Write tests for critical workflows and access boundaries.
10. Keep documentation updated as implementation decisions are made.

Do not invent final salary terms, commission slabs, employee identities,
team sizes, working hours or legal policies. Make them configurable and
mark unresolved decisions clearly.

### Suggested first end-to-end workflow

Implement this complete path first:

**Founder creates manager → Manager adds employee → Employee receives
account → Manager assigns task → Employee updates task → Manager
approves task → Founder sees the result in the dashboard.**

Then implement:

**Employee creates lead → Manager reviews lead → Executive follows up →
Proposal is sent → Deal is won → Payment is verified → Client is created
→ Revenue and eligible performance score are updated.**

This validates the foundation before building payroll and advanced
automation.

------------------------------------------------------------------------

## 25. Open business decisions to confirm before production

Keep these configurable until the owner approves them:

-   Final product name and domain.
-   Departments included in the first release.
-   Final role and permission matrix.
-   Whether external clients receive portal access in the first release
    or later.
-   Actual employee and manager salary agreements.
-   Confirmed-deal definition.
-   Minimum sales eligibility rules.
-   Commission/incentive slabs.
-   Treatment of refunds, partial payments and split deals.
-   Working hours, attendance and leave policies.
-   Final ranking weights and tie-break rules.
-   Employee document requirements and retention periods.
-   Payroll approval roles.
-   Countries and currencies supported at launch.
-   Notification providers.
-   Hosting and storage provider.

**Product outcome:** VMD WorkOS should become the single operational
system through which VMD manages its people, tasks, sales pipeline,
clients, delivery, performance and employee administration---while
keeping sensitive information secure and the mobile interface
exceptionally compact.
