# Meroj Blog API

Independent FastAPI service for the Meroj Blog CMS. It is isolated from OMR and Mandat databases and services.

## Local development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8100
```

Set `DATABASE_URL` to a dedicated `meroj_blog` PostgreSQL database. Never use the OMR database URL. Apply migrations with `alembic upgrade head`, then create the first admin interactively using `python -m scripts.create_admin`.

## Public API

- `GET /api/v1/health`, `GET /api/v1/ready`
- `GET /api/v1/blog/articles` — published list, pagination and category filter
- `GET /api/v1/blog/articles/{slug}` — article, tags, YouTube URL and gallery
- `GET /api/v1/blog/articles/{slug}/related`
- `GET /api/v1/blog/latest`, `GET /api/v1/blog/popular`
- `GET /api/v1/blog/search?q=...`
- `GET /api/v1/blog/categories`, `GET /api/v1/blog/tags`, `GET /api/v1/blog/tags/{slug}`
- `POST /api/v1/blog/articles/{slug}/view` — cookie-deduplicated aggregate counter

## Admin API

Admin routes require an active administrator session. State-changing routes require the `X-CSRF-Token` header matching the CSRF cookie.

- `POST /api/v1/admin/auth/login`, `GET /api/v1/admin/auth/me`, `POST /api/v1/admin/auth/logout`
- `GET /api/v1/admin/stats`, `GET /api/v1/admin/articles`, `GET /api/v1/admin/articles/{id}`
- `POST /api/v1/admin/articles`, `PUT /api/v1/admin/articles/{id}`, `PATCH /api/v1/admin/articles/{id}/status`, `DELETE /api/v1/admin/articles/{id}`
- `GET /api/v1/admin/categories`, `POST /api/v1/admin/categories`
- `GET /api/v1/admin/media`, `POST /api/v1/admin/media`, `DELETE /api/v1/admin/media/{id}`

Article HTML is sanitized on write. Uploads are restricted to verified JPG, PNG, WebP, GIF, MP4 and WebM with configurable limits; filenames are random and media is stored outside the repository.

## Production boundary

Bind the API to `127.0.0.1:8100` behind a dedicated Nginx server block. Use a dedicated Linux account, PostgreSQL database/role, media directory and environment file. Configure a strong JWT secret, HTTPS cookies, explicit CORS origins, Nginx request-size limits and login rate limiting. Do not reuse OMR secrets, tables, or services.

Run tests from this directory with `pytest -q`. No production deployment is performed by this branch.

CI runs unit tests on this branch.

Router registration is included in the automated test suite.
