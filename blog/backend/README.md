# Meroj Blog API

Independent FastAPI service for the Meroj Blog CMS. It is intentionally isolated from the existing OMR services and database.

## Local development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8100
```

## Database

Set `DATABASE_URL` to the dedicated `meroj_blog` PostgreSQL database. Never use the OMR database URL. Apply schema migrations from this directory:

```bash
alembic upgrade head
```

Create the first administrator interactively after the migration:

```bash
python -m scripts.create_admin
```

The password is entered without echo and is hashed with Argon2. Do not add administrator credentials to source control.

## API

Public endpoints:

- `GET /api/v1/health` — process liveness.
- `GET /api/v1/ready` — database readiness.
- `GET /api/v1/blog/articles` — published article list, with pagination and optional `category` slug.
- `GET /api/v1/blog/articles/{slug}` — published article detail.
- `GET /api/v1/blog/categories` — categories containing published articles.

Admin endpoints use an HttpOnly session cookie. State-changing endpoints require the `X-CSRF-Token` header matching the `meroj_blog_csrf` cookie.

- `POST /api/v1/admin/auth/login`
- `GET /api/v1/admin/auth/me`
- `POST /api/v1/admin/auth/logout`
- `GET /api/v1/admin/articles`
- `POST /api/v1/admin/articles`
- `PUT /api/v1/admin/articles/{id}`
- `PATCH /api/v1/admin/articles/{id}/status`
- `DELETE /api/v1/admin/articles/{id}`
- `GET /api/v1/admin/categories`
- `POST /api/v1/admin/categories`

Article HTML is sanitized on write using an explicit allowlist. Admin endpoints are not public and require an active administrator session.

## Deployment boundary

- Bind the service to `127.0.0.1:8100` behind Nginx.
- Use a dedicated Linux account and dedicated PostgreSQL role/database.
- Never reuse OMR credentials, tables, or environment files.
- Production must use a strong random `JWT_SECRET`, `APP_ENV=production`, `COOKIE_SECURE=true`, and HTTPS.
- Configure rate limiting at the reverse proxy before enabling public admin login.
- Production secrets must be supplied through the server environment, never committed.
