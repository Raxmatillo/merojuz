import re
import unicodedata
from datetime import datetime, timezone

import nh3
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload, selectinload

from app.auth import get_current_admin, require_csrf
from app.db import get_db
from app.models import AdminUser, Article, ArticleMedia, ArticleTag, AuditLog, Category, MediaAsset, Tag
from app.schemas import ArticleDetail, ArticleListItem, ArticleStatusUpdate, ArticleWrite, CategoryPublic, CategoryWrite

router = APIRouter(prefix="/admin", tags=["admin CMS"])
_ALLOWED_HTML_TAGS = {"p", "br", "h2", "h3", "h4", "ul", "ol", "li", "strong", "b", "em", "i", "u", "blockquote", "a", "hr", "pre", "code"}
_ALLOWED_HTML_ATTRIBUTES = {"a": {"href", "title", "target", "rel"}}


def _slugify(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-")


def _audit(db: Session, admin: AdminUser, action: str, entity_type: str, entity_id: int | None, request: Request) -> None:
    db.add(AuditLog(actor_admin_id=admin.id, action=action, entity_type=entity_type, entity_id=str(entity_id) if entity_id else None, ip_address=request.client.host if request.client else None))


def _sync_gallery(db: Session, article: Article, media_ids: list[int]) -> None:
    unique_ids = list(dict.fromkeys(media_ids))
    if unique_ids:
        assets = db.scalars(select(MediaAsset).where(MediaAsset.id.in_(unique_ids))).all()
        if len(assets) != len(unique_ids):
            raise HTTPException(status_code=404, detail="Galereya uchun media fayl topilmadi")
        by_id = {asset.id: asset for asset in assets}
    else:
        by_id = {}
    article.media_links.clear()
    for position, media_id in enumerate(unique_ids):
        article.media_links.append(ArticleMedia(media=by_id[media_id], position=position))


def _sync_tags(db: Session, article: Article, names: list[str]) -> None:
    article.tag_links.clear()
    for name in names:
        slug = _slugify(name)
        if not slug:
            continue
        tag = db.scalar(select(Tag).where(Tag.slug == slug))
        if tag is None:
            tag = Tag(name=name, slug=slug)
            db.add(tag)
            db.flush()
        article.tag_links.append(ArticleTag(tag=tag))


@router.get("/articles", response_model=list[ArticleListItem])
def admin_articles(db: Session = Depends(get_db), admin: AdminUser = Depends(get_current_admin)):
    return db.scalars(select(Article).options(joinedload(Article.category)).order_by(Article.updated_at.desc())).unique().all()


@router.post("/articles", response_model=ArticleDetail, status_code=status.HTTP_201_CREATED)
def create_article(payload: ArticleWrite, request: Request, db: Session = Depends(get_db), admin: AdminUser = Depends(get_current_admin)):
    require_csrf(request)
    if db.scalar(select(Article.id).where(Article.slug == payload.slug)):
        raise HTTPException(status_code=409, detail="Bu slug allaqachon mavjud")
    if payload.category_id is not None and db.get(Category, payload.category_id) is None:
        raise HTTPException(status_code=404, detail="Kategoriya topilmadi")
    data = payload.model_dump(exclude={"tags", "gallery_media_ids"})
    data["content"] = nh3.clean(data["content"], tags=_ALLOWED_HTML_TAGS, attributes=_ALLOWED_HTML_ATTRIBUTES, url_schemes={"http", "https", "mailto"})
    article = Article(**data, author_id=admin.id)
    db.add(article)
    db.flush()
    _sync_tags(db, article, payload.tags)
    _sync_gallery(db, article, payload.gallery_media_ids)
    _audit(db, admin, "article.create", "article", article.id, request)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Maqolani saqlashda noyob qiymat to‘qnashuvi") from exc
    return _load_article(db, article.id)


def _load_article(db: Session, article_id: int) -> ArticleDetail:
    article = db.scalars(select(Article).options(joinedload(Article.category), selectinload(Article.tag_links).joinedload(ArticleTag.tag), selectinload(Article.media_links).joinedload(ArticleMedia.media)).where(Article.id == article_id)).unique().first()
    if article is None:
        raise HTTPException(status_code=404, detail="Maqola topilmadi")
    result = ArticleDetail.model_validate(article)
    result.tags = [link.tag.name for link in article.tag_links]
    result.gallery = [{"position": link.position, "caption": link.caption, "alt_text": link.alt_text, "media": link.media} for link in article.media_links]
    return result


@router.put("/articles/{article_id}", response_model=ArticleDetail)
def update_article(article_id: int, payload: ArticleWrite, request: Request, db: Session = Depends(get_db), admin: AdminUser = Depends(get_current_admin)):
    require_csrf(request)
    article = db.get(Article, article_id)
    if article is None:
        raise HTTPException(status_code=404, detail="Maqola topilmadi")
    duplicate = db.scalar(select(Article.id).where(Article.slug == payload.slug, Article.id != article_id))
    if duplicate:
        raise HTTPException(status_code=409, detail="Bu slug boshqa maqolada ishlatilgan")
    if payload.category_id is not None and db.get(Category, payload.category_id) is None:
        raise HTTPException(status_code=404, detail="Kategoriya topilmadi")
    data = payload.model_dump(exclude={"tags"})
    data["content"] = nh3.clean(data["content"], tags=_ALLOWED_HTML_TAGS, attributes=_ALLOWED_HTML_ATTRIBUTES, url_schemes={"http", "https", "mailto"})
    for key, value in data.items():
        setattr(article, key, value)
    _sync_tags(db, article, payload.tags)
    _sync_gallery(db, article, payload.gallery_media_ids)
    _audit(db, admin, "article.update", "article", article.id, request)
    db.commit()
    return _load_article(db, article.id)


@router.patch("/articles/{article_id}/status", response_model=ArticleDetail)
def change_article_status(article_id: int, payload: ArticleStatusUpdate, request: Request, db: Session = Depends(get_db), admin: AdminUser = Depends(get_current_admin)):
    require_csrf(request)
    article = db.get(Article, article_id)
    if article is None:
        raise HTTPException(status_code=404, detail="Maqola topilmadi")
    if payload.status == "published":
        if not article.title or not article.content.strip() or not article.excerpt:
            raise HTTPException(status_code=422, detail="Nashr qilish uchun maqola to‘liq bo‘lishi kerak")
        article.published_at = article.published_at or datetime.now(timezone.utc)
    article.status = payload.status
    _audit(db, admin, f"article.{payload.status}", "article", article.id, request)
    db.commit()
    return _load_article(db, article.id)


@router.delete("/articles/{article_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_article(article_id: int, request: Request, db: Session = Depends(get_db), admin: AdminUser = Depends(get_current_admin)) -> Response:
    require_csrf(request)
    article = db.get(Article, article_id)
    if article is None:
        raise HTTPException(status_code=404, detail="Maqola topilmadi")
    _audit(db, admin, "article.delete", "article", article.id, request)
    db.delete(article)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/categories", response_model=list[CategoryPublic])
def admin_categories(db: Session = Depends(get_db), admin: AdminUser = Depends(get_current_admin)):
    return db.scalars(select(Category).order_by(Category.name.asc())).all()


@router.post("/categories", response_model=CategoryPublic, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryWrite, request: Request, db: Session = Depends(get_db), admin: AdminUser = Depends(get_current_admin)):
    require_csrf(request)
    category = Category(**payload.model_dump())
    db.add(category)
    _audit(db, admin, "category.create", "category", None, request)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Kategoriya nomi yoki slug band") from exc
    db.refresh(category)
    return category
