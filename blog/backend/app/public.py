from datetime import datetime, timezone
from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session, joinedload, selectinload

from app.db import get_db
from app.config import get_settings
from app.models import Article, ArticleMedia, ArticleTag, Category, Tag
from app.schemas import ArticleDetail, ArticleListItem, CategoryPublic, PaginatedArticles, TagPublic

router = APIRouter(prefix="/blog", tags=["public blog"])


def _published_filter():
    return (Article.status == "published", Article.published_at.is_not(None), Article.published_at <= datetime.now(timezone.utc))


@router.get("/articles", response_model=PaginatedArticles)
def list_articles(
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=50),
    category: str | None = Query(None, min_length=1, max_length=120),
    db: Session = Depends(get_db),
):
    filters = list(_published_filter())
    if category:
        filters.append(Article.category.has(Category.slug == category))

    total = db.scalar(select(func.count(Article.id)).where(*filters)) or 0
    statement = (
        select(Article)
        .options(joinedload(Article.category))
        .where(*filters)
        .order_by(Article.published_at.desc(), Article.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = db.scalars(statement).unique().all()
    return PaginatedArticles(
        items=[ArticleListItem.model_validate(item) for item in items],
        page=page,
        page_size=page_size,
        total=total,
        pages=ceil(total / page_size) if total else 0,
    )


@router.get("/articles/{slug}", response_model=ArticleDetail)
def get_article(slug: str, db: Session = Depends(get_db)):
    statement = (
        select(Article)
        .options(joinedload(Article.category), selectinload(Article.tag_links).joinedload(ArticleTag.tag), selectinload(Article.media_links).joinedload(ArticleMedia.media))
        .where(Article.slug == slug, *_published_filter())
    )
    article = db.scalars(statement).unique().first()
    if article is None:
        raise HTTPException(status_code=404, detail="Article not found")
    result = ArticleDetail.model_validate(article)
    result.tags = [link.tag.name for link in article.tag_links]
    result.gallery = [{"position": link.position, "caption": link.caption, "alt_text": link.alt_text, "media": link.media} for link in article.media_links]
    return result


@router.get("/categories", response_model=list[CategoryPublic])
def list_categories(db: Session = Depends(get_db)):
    statement = (
        select(Category)
        .join(Article, Article.category_id == Category.id)
        .where(*_published_filter())
        .group_by(Category.id)
        .order_by(Category.name.asc())
    )
    return db.scalars(statement).all()


@router.get("/latest", response_model=list[ArticleListItem])
def latest_articles(limit: int = Query(6, ge=1, le=20), db: Session = Depends(get_db)):
    statement = select(Article).options(joinedload(Article.category)).where(*_published_filter()).order_by(Article.published_at.desc()).limit(limit)
    return db.scalars(statement).unique().all()


@router.get("/popular", response_model=list[ArticleListItem])
def popular_articles(limit: int = Query(6, ge=1, le=20), db: Session = Depends(get_db)):
    statement = select(Article).options(joinedload(Article.category)).where(*_published_filter()).order_by(Article.view_count.desc(), Article.published_at.desc()).limit(limit)
    return db.scalars(statement).unique().all()


@router.get("/search", response_model=PaginatedArticles)
def search_articles(q: str = Query(min_length=2, max_length=120), page: int = Query(1, ge=1), page_size: int = Query(12, ge=1, le=50), db: Session = Depends(get_db)):
    term = f"%{q.strip()}%"
    filters = (*_published_filter(), (Article.title.ilike(term) | Article.excerpt.ilike(term) | Article.content.ilike(term)))
    total = db.scalar(select(func.count(Article.id)).where(*filters)) or 0
    statement = select(Article).options(joinedload(Article.category)).where(*filters).order_by(Article.published_at.desc()).offset((page-1)*page_size).limit(page_size)
    items = db.scalars(statement).unique().all()
    return PaginatedArticles(items=items, page=page, page_size=page_size, total=total, pages=ceil(total/page_size) if total else 0)


@router.get("/tags", response_model=list[TagPublic])
def list_tags(db: Session = Depends(get_db)):
    statement = select(Tag).join(ArticleTag, ArticleTag.tag_id == Tag.id).join(Article, Article.id == ArticleTag.article_id).where(*_published_filter()).group_by(Tag.id).order_by(func.count(Article.id).desc(), Tag.name.asc())
    return db.scalars(statement).all()


@router.get("/tags/{slug}", response_model=PaginatedArticles)
def articles_by_tag(slug: str, page: int = Query(1, ge=1), page_size: int = Query(12, ge=1, le=50), db: Session = Depends(get_db)):
    tag = db.scalar(select(Tag).where(Tag.slug == slug))
    if tag is None:
        raise HTTPException(status_code=404, detail="Tag not found")
    filters = (*_published_filter(), Article.tag_links.any(ArticleTag.tag_id == tag.id))
    total = db.scalar(select(func.count(Article.id)).where(*filters)) or 0
    statement = select(Article).options(joinedload(Article.category)).where(*filters).order_by(Article.published_at.desc()).offset((page-1)*page_size).limit(page_size)
    items = db.scalars(statement).unique().all()
    return PaginatedArticles(items=items, page=page, page_size=page_size, total=total, pages=ceil(total/page_size) if total else 0)


@router.get("/articles/{slug}/related", response_model=list[ArticleListItem])
def related_articles(slug: str, limit: int = Query(4, ge=1, le=12), db: Session = Depends(get_db)):
    article = db.scalar(select(Article).where(Article.slug == slug, *_published_filter()))
    if article is None:
        raise HTTPException(status_code=404, detail="Article not found")
    shared_tags = select(ArticleTag.article_id).where(ArticleTag.tag_id.in_(select(ArticleTag.tag_id).where(ArticleTag.article_id == article.id)))
    statement = (
        select(Article)
        .options(joinedload(Article.category))
        .where(Article.id != article.id, *_published_filter())
        .order_by(
            (Article.category_id == article.category_id).desc() if article.category_id else Article.published_at.desc(),
            Article.id.in_(shared_tags).desc(),
            Article.published_at.desc(),
        )
        .limit(limit)
    )
    return db.scalars(statement).unique().all()


@router.post("/articles/{slug}/view", status_code=204)
def register_article_view(slug: str, request: Request, db: Session = Depends(get_db)):
    article = db.scalar(select(Article).where(Article.slug == slug, *_published_filter()))
    if article is None:
        raise HTTPException(status_code=404, detail="Article not found")
    cookie_name = f"meroj_blog_view_{article.id}"
    if request.cookies.get(cookie_name):
        return Response(status_code=204)
    user_agent = (request.headers.get("user-agent") or "").lower()
    if not any(bot in user_agent for bot in ("bot", "crawler", "spider", "slurp")):
        db.execute(update(Article).where(Article.id == article.id).values(view_count=Article.view_count + 1))
        db.commit()
    result = Response(status_code=204)
    settings = get_settings()
    result.set_cookie(cookie_name, "1", max_age=21600, httponly=True, secure=settings.cookie_secure or settings.app_env == "production", samesite="lax", path="/")
    return result
