# Meroj Blog deployment plan

This is a deployment runbook only. It does not deploy anything or modify the existing OMR/Mandat services.

## Isolation requirements

- Frontend: a separate Vercel project with Root Directory `blog/frontend`.
- API: separate systemd service on the Contabo VPS, bound only to `127.0.0.1:8100`.
- Database: PostgreSQL database `meroj_blog` and dedicated role `meroj_blog_user`.
- Media: `/var/lib/meroj-blog/media`, owned by a dedicated Linux service account.
- Domain: `blog-api.meroj.uz` for the API. Public canonical URLs remain `https://www.meroj.uz/blog/...`.
- Never reuse OMR database credentials, tables, environment files, ports or systemd unit.

## Vercel preview

1. Create a separate Vercel project from `Raxmatillo/merojuz`.
2. Set Root Directory to `blog/frontend`, Framework Preset to Next.js, Node.js 22.
3. Add `BLOG_NOINDEX=true` and `NEXT_PUBLIC_SITE_URL` for the preview origin.
4. Set `BLOG_API_URL` and `NEXT_PUBLIC_BLOG_API_URL` only after the staging API has HTTPS and explicit CORS origins.
5. Keep the preview deployment separate from the current production Meroj project.

## Same-origin /blog routing

The existing Meroj website is a separate static Vercel project. To serve Blog at `www.meroj.uz/blog`, configure a rewrite in the existing site's Vercel project to the verified Blog frontend deployment URL, preserving the `/blog/:path*` path. Do this only after the Blog preview URL is known and tested. Do not guess the destination or change the production rewrite before approval. A dedicated `blog.meroj.uz` preview can be used during design review.

## API service

1. Create a dedicated Linux account such as `meroj-blog`.
2. Create a dedicated PostgreSQL database and role; generate the password on the server and never paste it into chat or commit it.
3. Place the backend checkout in a dedicated directory, create a Python virtual environment and install `blog/backend/requirements.txt`.
4. Create an environment file outside Git with `APP_ENV=production`, strong random `JWT_SECRET`, `COOKIE_SECURE=true`, dedicated `DATABASE_URL`, `CORS_ORIGINS`, `MEDIA_ROOT=/var/lib/meroj-blog/media`, and `MEDIA_PUBLIC_BASE_URL=https://blog-api.meroj.uz/media`.
5. Run `alembic upgrade head` and create the first admin interactively using `python -m scripts.create_admin`.
6. Add a dedicated systemd unit with `uvicorn app.main:app --host 127.0.0.1 --port 8100`.
7. Add a separate Nginx server block and TLS certificate for `blog-api.meroj.uz`. Set an upload body limit consistent with the configured video limit. Add a login rate limit in the Nginx http context and apply it only to the Blog login route.
8. Verify `/api/v1/health`, `/api/v1/ready`, admin login, CORS, cookies, media uploads and backups.

## Release gates

- Backend pytest and frontend Next.js production build must pass.
- Run API integration and media upload tests against a disposable database.
- Verify robots and sitemap on staging; staging must remain noindex.
- Test draft access control, CSRF, login throttling, XSS sanitization, file type/size checks, gallery display, view deduplication, latest/popular/related/search.
- Verify the Vercel rewrite and canonical URL behaviour before enabling the Blog on the main domain.
- Back up the Blog database and media separately before production release.
- Production deployment, DNS changes, Nginx changes and migrations require explicit approval.
