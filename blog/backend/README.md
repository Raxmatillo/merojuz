# Meroj Blog API

Independent API service for the Meroj Blog CMS. It is intentionally isolated from the existing OMR services and database.

## Local development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8100
```

Health check: `GET /api/v1/health`.

## Deployment boundary

- Bind the service to `127.0.0.1:8100` behind Nginx.
- Use a dedicated Linux account and dedicated PostgreSQL role/database.
- Never reuse OMR credentials, tables, or environment files.
- Production secrets must be supplied through the server environment, never committed.
