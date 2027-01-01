# Meroj Blog — Feature Scope

This document defines the agreed product scope for the Blog CMS. It is additive to the existing Meroj platform and must remain isolated from the OMR and Mandat applications.

## 1. Article content and media

Each article supports:
- Title, unique slug, short excerpt, rich-text body, author, category, tags and publication status (draft, published, archived).
- Cover image with alternative text.
- Inline image uploads and captions/credits.
- Image galleries/albums with multiple images, ordering, captions and alt text. Gallery images must be usable in responsive layouts and lightboxes.
- YouTube video embeds by validated YouTube URL or video ID, with a thumbnail, accessible title and privacy-enhanced embed where practical.
- Direct video uploads as a separate media type, subject to strict file-size/type limits and storage capacity. Prefer object storage/CDN for larger videos; do not store large video binaries in the Git repository or PostgreSQL. The CMS should support an upload limit/configuration and show the allowed formats and maximum size.
- Media library to browse, reuse, replace metadata and remove unreferenced assets safely.

## 2. Public discovery and engagement

Public Blog pages/components:
- Blog home with featured/latest articles, category navigation and pagination.
- Article detail page with cover, publication/update dates, author, category, tags, reading time and share metadata.
- Latest articles section.
- Related articles selected primarily by shared category/tags, excluding the current article.
- Popular / most-viewed articles, with a defined time window (all-time initially; optional 7-day/30-day later).
- Category and tag archive pages with crawlable pagination.
- Search across published article titles, excerpts and content.
- Breadcrumbs and clear internal links between articles, categories and tags.
- View counter on article pages and a popular-articles endpoint/widget.

## 3. View-count integrity and privacy

- Count a view only for a published article.
- Avoid accidental double counting from refreshes or repeated API calls: use a short-lived anonymous deduplication token/cookie or privacy-preserving session key with a configurable counting window.
- Do not require a user account to read articles.
- Do not store raw IP addresses for analytics. If abuse protection requires network-derived signals, use short-lived, minimized, non-reversible data and document retention.
- Make view increments atomic in the database; expose aggregate counts only.
- Keep admin preview traffic and bots/known crawlers out of public popularity counts where practical.
- Add indexes for article status/publication date, slug, category/tag relations and view aggregation. Do not run an unindexed full-table count on every page request at scale.

## 4. SEO and search-engine readiness

SEO is a release requirement, not a later cosmetic task:
- Server-rendered or statically generated public article, category and tag pages. Do not rely on client-only rendering for article content.
- Stable, human-readable canonical URLs under https://www.meroj.uz/blog/...; one canonical URL per page and correct redirects for changed slugs.
- Unique SEO title and meta description with sensible fallbacks; canonical link; Open Graph and Twitter metadata; absolute, crawlable image URLs.
- Article structured data using Schema.org BlogPosting (headline, description, image, author, publisher, datePublished, dateModified, mainEntityOfPage). Use VideoObject only when the page actually contains a video and all required metadata is available. Add BreadcrumbList where appropriate.
- XML sitemap index or sitemap including published articles, categories and tags; accurate lastmod; exclude drafts, previews, admin pages, search-result pages and noindex pages.
- Correct robots.txt; staging and preview deployments must be noindex and preferably access-protected.
- Semantic HTML, one clear H1, descriptive image alt text, accessible links, responsive performance, optimized images, lazy loading below the fold and Core Web Vitals awareness.
- Internal linking between latest/popular/related articles and category/tag archives.
- Social preview image support and sensible 404/410 handling.
- Search Console verification and sitemap submission are operational launch steps; indexing and rankings cannot be guaranteed.

## 5. Admin CMS

The single-admin CMS should support:
- Create/edit/delete articles; draft/publish/archive; preview before publishing.
- Manage categories and tags.
- Upload and manage image/video media and galleries.
- Set SEO title, meta description, canonical URL, social image and image alt text.
- Set YouTube video details and gallery ordering/captions.
- View per-article and aggregate views; identify most-viewed articles.
- Basic audit trail for content changes.

## 6. API and data model additions

Extend the isolated Blog schema/API with:
- Media assets and article-media relationships (including ordering, role, alt text, caption and media type).
- Gallery/album representation, either as an article gallery collection or ordered media group.
- YouTube video metadata/embeds linked to an article.
- Article view aggregates or a dedicated privacy-minimized view-event/aggregation table.
- Public endpoints for latest, popular, related, category/tag archives, search and article view registration.
- Admin endpoints for media, galleries and SEO metadata.

Keep Blog storage, database role, migrations, API service and environment configuration separate from OMR and Mandat. Migrations must be additive and tested against a disposable test database before staging or production.

## 7. Acceptance criteria

A feature is not complete until:
- Admin can create and publish an article containing text, images, a gallery and/or YouTube embed.
- Uploaded media is validated, safely stored and served over HTTPS; large video upload is not forced through the app server without explicit size limits and capacity planning.
- Public pages display latest, related and popular articles and accurate view totals.
- Repeat refreshes within the deduplication window do not inflate view totals.
- Article, category and tag pages render meaningful HTML on the server and have correct canonical/meta/structured data.
- Sitemap and robots rules are correct; drafts and previews are not indexable.
- Automated tests cover media validation, permissions, view deduplication, popular/related queries and SEO metadata.
- Production deployment is not performed until staging checks, backup and rollback steps are agreed.
