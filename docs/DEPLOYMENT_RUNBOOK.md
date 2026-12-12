# VMD Production Deployment & Backup Runbook

## 1. Environment Variables
Copy `.env.example` to `.env` on the production server and set:
- `DJANGO_ENV=prod`
- `DJANGO_SECRET_KEY=<64-char random secret>`
- `DJANGO_ALLOWED_HOSTS=vmdonline.in,www.vmdonline.in`
- `DJANGO_CSRF_TRUSTED_ORIGINS=https://vmdonline.in,https://www.vmdonline.in`
- `DATABASE_URL=postgres://vmd_user:<password>@127.0.0.1:5432/vmd_prod`
- `REDIS_URL=redis://127.0.0.1:6379/1`

## 2. Release & Migration Sequence
```bash
python manage.py migrate --noinput
python manage.py seed_vmd_data
python manage.py collectstatic --noinput
DJANGO_ENV=prod python manage.py check --deploy
```

## 3. Health & Readiness Probes
- Liveness: `GET /healthz/` -> `200 OK` (`{"status": "ok"}`)
- Readiness: `GET /readyz/` -> `200 OK` (verifies PostgreSQL + Redis connectivity)

## 4. Daily Encrypted PostgreSQL Backup & Restore Drill
```bash
# Backup
pg_dump -Fc "$DATABASE_URL" > "/var/backups/vmd/vmd_$(date +%F).dump"

# Verify Restore into staging DB
pg_restore --clean --if-exists -d "$STAGING_DATABASE_URL" "/var/backups/vmd/vmd_$(date +%F).dump"
```
