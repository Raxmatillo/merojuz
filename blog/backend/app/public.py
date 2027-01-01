from datetime import datetime, timezone
from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.db import get_db
from app.models import Article, ArticleTag, Category, Tag
from app.schemas import ArticleDetail, ArticleListItem, CategoryPublic, PaginatedArticles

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
        .options(joinedload(Article.category), selectinload(Article.tag_links).joinedload(ArticleTag.tag))
        .where(Article.slug == slug, *_published_filter())
    )
    article = db.scalars(statement).unique().first()
    if article is None:
        raise HTTPException(status_code=404, detail="Article not found")
    result = ArticleDetail.model_validate(article)
    result.tags = [link.tag.name for link in article.tag_links]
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
