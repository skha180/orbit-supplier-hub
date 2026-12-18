# ORBIT Supplier Hub

A new, independent Django project for supplier accounts and mail inventory. It has its own login, supplier tables, templates and deployment. It can use the same Neon PostgreSQL database as ORBIT, but creates only tables prefixed `supplier_portal_`; it does not alter ORBIT buyer, wallet or catalogue tables.

## Features
- Supplier registration/login, phone, gender, referral code and referral attribution.
- Supplier dashboard, inventory submission and stock tracking.
- Separate mail inventory records with passwords encrypted at rest using Fernet.
- Staff control centre for suppliers, stock review, supplier cost and ORBIT selling price.
- Private token-authenticated API for ORBIT to pull approved stock.
- Mobile-first Android-app-inspired UI, bottom navigation, responsive cards, animated dashboard and copyable referral link.
- Django admin and audit log.

## Local run
1. `python -m venv .venv` then activate it.
2. `pip install -r requirements.txt`
3. No `.env` file is required for local development. Without a `DEBUG` environment variable or Render hostname, settings automatically enable local DEBUG mode and use HTTP. If you want to use Neon locally, set `DATABASE_URL` in PowerShell; Neon SSL is enabled automatically.
4. Generate encryption key:
   `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`
5. Generate sync token:
   `python -c "import secrets; print(secrets.token_urlsafe(48))"`
6. `python manage.py migrate`
7. `python manage.py createsuperuser`
8. `python manage.py runserver`

## Deploy
Push this directory to a NEW Git repository and create a new Render Web Service. Set `DATABASE_URL` to the Neon connection string, `CREDENTIAL_ENCRYPTION_KEY`, `ORBIT_SYNC_TOKEN`, `SECRET_KEY`, and `ALLOWED_HOSTS`. The included `render.yaml` and `build.sh` configure deployment. After first deploy, open Render Shell and run `python manage.py createsuperuser`.

Use the Neon connection string with SSL. Prefer a dedicated DB role for this project. Since the database is shared, never run `flush`, drop schemas, or destructive migrations. This project creates only its own supplier tables.

## Routes
`/` home, `/register/`, `/login/`, `/dashboard/`, `/inventory/`, `/inventory/add/`, `/control/` (staff), `/admin/`, `/api/orbit/available-mails/`, `/health/`.

## ORBIT integration
The API endpoint is a private server-to-server pull endpoint. It returns available stock including fulfilment credentials only when called with `Authorization: Bearer <ORBIT_SYNC_TOKEN>`. Keep the token only in server environment variables; never call from browser JS or log response bodies. ORBIT should import into its existing Mail product and stock model using `supplier_reference` as an idempotency key. This project deliberately does not write into ORBIT catalogue tables. See `docs/ORBIT_INTEGRATION.md`.

## Credential security
Passwords are encrypted before storage. The encryption key must remain stable and backed up securely; losing it makes encrypted credentials unrecoverable. The API decrypts only for authenticated ORBIT server requests. Do not put real credentials in screenshots, logs, support tickets or email.
