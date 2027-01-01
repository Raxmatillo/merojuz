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

Public API endpoints:

- `GET /api/v1/health` — process liveness.
- `GET /api/v1/ready` — database readiness.
- `GET /api/v1/blog/articles` — published article list, with pagination and optional `category` slug.
- `GET /api/v1/blog/articles/{slug}` — published article detail.
- `GET /api/v1/blog/categories` — categories containing published articles.

## Deployment boundary

- Bind the service to `127.0.0.1:8100` behind Nginx.
- Use a dedicated Linux account and dedicated PostgreSQL role/database.
- Never reuse OMR credentials, tables, or environment files.
- Production secrets must be supplied through the server environment, never committed.
