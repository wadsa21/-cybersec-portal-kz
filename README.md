# CyberSec Client Portal (KZ)

Self-service portal for a cybersecurity-as-a-service provider. Clients manage
their own subscription to audit / pentest / SOC monitoring, view findings and
alerts on their assets, track remediation, and export compliance status.

> This is a **client-facing portal**, not an offensive tool. Findings and alerts
> are entered by the provider's analysts (Django admin) or pushed by external
> tools (scanners, SIEM) via a validated ingest API. No exploit or attack logic.

## Stack
- Backend: Django + DRF, Celery + Redis, PostgreSQL
- Auth: JWT + **mandatory TOTP MFA**
- Frontend: React + TypeScript + Vite + TanStack Query (built in a later step)
- Storage: S3-compatible with server-side encryption (reports & evidence)

## Security-by-design
- **Tenant isolation** enforced centrally (`apps/common`): org A can never read
  or write org B's data — proven by tests that run *before* features.
- Field-level encryption for sensitive finding data (`EncryptedTextField`).
- Append-only audit log of access to findings/incidents.
- Rate-limited, strictly-validated webhook ingest for untrusted external input.
- Secrets via environment only.

## Run locally (Docker — recommended)
```bash
cp backend/.env.example backend/.env   # then set FIELD_ENCRYPTION_KEY & SECRET_KEY
docker compose up --build
# API:    http://localhost:8000/
# Health: http://localhost:8000/health/
# Docs:   http://localhost:8000/api/docs/
```

## Run tests without Docker
`DATABASE_URL` unset ⇒ SQLite, so the suite runs on a bare machine:
```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest
```

## Frontend (client portal)
```bash
cd frontend
npm install
npm run dev        # http://localhost:5173 (proxies /api, /ingest to :8000)
npm run build      # typecheck + production build
```
Screens: Login/Register + MFA setup · Onboarding (org/assets/invite) · Findings ·
Monitoring (incidents + SLA + trend) · Compliance (ЕТ checklist + export) ·
Catalog & orders · Billing · Notification preferences.

## Seed demo data
```bash
cd backend && source .venv/bin/activate
python manage.py seed_catalog
python manage.py seed_compliance
python manage.py createsuperuser   # to enter findings/incidents via /admin/
```

## Build status — MVP complete
- [x] Step 0 — skeleton: Django/DRF/Celery, health-check, JWT + MFA
- [x] Step 1 — organizations/assets + **tenant-isolation tests**
- [x] Step 2 — catalog & self-service service orders
- [x] Step 3 — findings + encrypted evidence + client-status workflow + audit
- [x] Step 4 — incidents + validated webhook ingest + notifications
- [x] Step 5 — compliance (KZ ЕТ checklist + export)
- [x] Step 6 — billing (models + UI, no real gateway)
- [x] Step 7 — React client portal (Vite + TS + TanStack Query)
- [x] Step 8 — provider admin (Django admin for findings/incidents/orders/ingest tokens)

23 backend tests passing; frontend typechecks and builds. Verified end-to-end
against a live server (register→org→asset→order→ingest→findings→compliance).
# -cybersec-portal-kz
