# VMD Online & VMD WorkOS — Technology Stack & Architecture

## 1. Backend
- **Framework:** Django 6.0 (Python 3.12 on Oracle Linux / 3.13 local)
- **WSGI Server:** Gunicorn (`config.wsgi:application`, 3 sync workers on `0.0.0.0:8001` via `systemd` service `vmd-online.service`)
- **Authentication & RBAC:** Custom `accounts.User` model with `MultiFieldAuthBackend` (login via Username, Email, or Mobile), 6-digit email OTP first-time verification, and role-based access (`SUPER_ADMIN`, `SALES_MANAGER`, `SALES_EXECUTIVE`, `PROJECT_MANAGER`, `DEVELOPER`, `DESIGNER`, `ACCOUNTANT`, `CLIENT_PORTAL`)
- **Apps:**
  - `apps/marketing`: Public website, Services & Vertical OS pages (`EducationOS`, `HealthOS`, `RealEstateOS`, `CommerceOS`, `Guest Experience Suite`), Careers & Job Openings, Offer Acceptance & Payout Onboarding (`/onboarding/<offer_id>/`)
  - `apps/workspace`: VMD WorkOS internal dashboard, Sales Discussions, Offer Letters, Team Login Requests & Approvals, Sales Targets, Activity Logs, Profile & Password Reset, Internal Sales Playbooks
  - `apps/crm`: Lead pipeline, Client Organizations, Quotations
  - `apps/accounts`: Custom User, RBAC permissions, Multi-field auth, Welcome & OTP emails
  - `apps/core`: Context processors, `SystemAuditLog`, caching, middleware

## 2. Database
- **Local Development:** SQLite (`db.sqlite3`)
- **Production (Oracle):** PostgreSQL / SQLite configured via `django-environ` (`DATABASE_URL` in `.env`) with Django ORM & migrations

## 3. Frontend
- **Templating:** Django Templates (`templates/base.html`, `templates/workspace/base_workspace.html`, `templates/partials/`)
- **CSS Framework & Icons:** Bootstrap 5.3.3 (`bootstrap.min.css`), Bootstrap Icons 1.11.3 (`bootstrap-icons.min.css`), custom design tokens (`static/css/tokens.css`, `static/css/vmd.css`)
- **JavaScript & Effects:** Vanilla JS (`static/js/vmd.js`), WebGL hero animation, `canvas-confetti` (Offer Acceptance celebration), Bootstrap 5 JS bundle (modals, offcanvas drawers, accordions)
- **Responsive Design:** Mobile-first (<350px safe), Apple-inspired Liquid Glass mobile drawer, floating dark-glass bottom navigation bar in WorkOS

## 4. Email, Media & SEO
- **Email / SMTP:** Gmail SMTP (`smtp.gmail.com:587`, TLS) via `EmailMultiAlternatives` (multipart plain-text + HTML) for Offer Letters, Welcome Credentials, and 6-digit OTPs
- **Media & Image Processing:** Pillow (auto-compression of uploaded resumes > 5 MB and Job OG images to `1200x630` JPEG)
- **SEO & Analytics:** Open Graph (`og:image` with `og-vmd-full.png`), Twitter cards, Google Tag Manager (`GTM-NCLTCK7Z`)

## 5. Infrastructure & Deployment
- **Server:** Oracle Cloud (`vmd-server`)
- **Reverse Proxy & SSL:** `vmd_nginx` (`nginx:alpine` Docker container on ports `80`/`443`) + Cloudflare DNS & SSL
- **Keep-Alive:** Inbuilt `cron` job (`*/3 * * * *`) pinging `https://vmdonline.in/` every 3 minutes
- **Version Control:** GitHub (`https://github.com/divy-mohan/vmd-online.git`)
