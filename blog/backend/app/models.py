from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class AdminUser(TimestampMixin, Base):
    __tablename__ = "blog_admin_users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true", nullable=False)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    articles: Mapped[list["Article"]] = relationship(back_populates="author")


class Category(TimestampMixin, Base):
    __tablename__ = "blog_categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(String(300))
    articles: Mapped[list["Article"]] = relationship(back_populates="category")


class Tag(TimestampMixin, Base):
    __tablename__ = "blog_tags"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(60), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)
    articles: Mapped[list["ArticleTag"]] = relationship(back_populates="tag", cascade="all, delete-orphan")


class ArticleTag(Base):
    __tablename__ = "blog_article_tags"
    __table_args__ = (UniqueConstraint("article_id", "tag_id", name="uq_blog_article_tag"),)

    article_id: Mapped[int] = mapped_column(ForeignKey("blog_articles.id", ondelete="CASCADE"), primary_key=True)
    tag_id: Mapped[int] = mapped_column(ForeignKey("blog_tags.id", ondelete="CASCADE"), primary_key=True)
    article: Mapped["Article"] = relationship(back_populates="tag_links")
    tag: Mapped[Tag] = relationship(back_populates="articles")


class MediaAsset(TimestampMixin, Base):
    __tablename__ = "blog_media_assets"

    id: Mapped[int] = mapped_column(primary_key=True)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(500), unique=True, nullable=False)
    public_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    alt_text: Mapped[str | None] = mapped_column(String(300))
    uploaded_by_id: Mapped[int | None] = mapped_column(ForeignKey("blog_admin_users.id", ondelete="SET NULL"))
    __table_args__ = (CheckConstraint("size_bytes > 0", name="ck_blog_media_positive_size"),)
    article_links: Mapped[list["ArticleMedia"]] = relationship(back_populates="media", cascade="all, delete-orphan")


class Article(TimestampMixin, Base):
    __tablename__ = "blog_articles"
    __table_args__ = (
        CheckConstraint("status IN ('draft', 'published', 'archived')", name="ck_blog_article_status"),
        CheckConstraint("reading_time_minutes >= 1", name="ck_blog_article_reading_time"),
        Index("ix_blog_articles_status_published", "status", "published_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    slug: Mapped[str] = mapped_column(String(200), unique=True, nullable=False, index=True)
    excerpt: Mapped[str] = mapped_column(String(320), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="draft", server_default="draft", nullable=False)
    cover_image_url: Mapped[str | None] = mapped_column(String(1000))
    cover_image_alt: Mapped[str | None] = mapped_column(String(300))
    seo_title: Mapped[str | None] = mapped_column(String(180))
    seo_description: Mapped[str | None] = mapped_column(String(320))
    canonical_url: Mapped[str | None] = mapped_column(String(1000))
    youtube_url: Mapped[str | None] = mapped_column(String(500))
    reading_time_minutes: Mapped[int] = mapped_column(Integer, default=1, server_default="1", nullable=False)
    view_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0", nullable=False)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)
    author_id: Mapped[int | None] = mapped_column(ForeignKey("blog_admin_users.id", ondelete="SET NULL"))
    category_id: Mapped[int | None] = mapped_column(ForeignKey("blog_categories.id", ondelete="SET NULL"))

    author: Mapped[AdminUser | None] = relationship(back_populates="articles")
    category: Mapped[Category | None] = relationship(back_populates="articles")
    tag_links: Mapped[list[ArticleTag]] = relationship(back_populates="article", cascade="all, delete-orphan")
    media_links: Mapped[list["ArticleMedia"]] = relationship(back_populates="article", cascade="all, delete-orphan", order_by="ArticleMedia.position")


class AuditLog(Base):
    __tablename__ = "blog_audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    actor_admin_id: Mapped[int | None] = mapped_column(ForeignKey("blog_admin_users.id", ondelete="SET NULL"))
    action: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_id: Mapped[str | None] = mapped_column(String(80))
    ip_address: Mapped[str | None] = mapped_column(String(45))
    details: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)


class ArticleMedia(Base):
    __tablename__ = "blog_article_media"
    __table_args__ = (UniqueConstraint("article_id", "media_id", name="uq_blog_article_media"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    article_id: Mapped[int] = mapped_column(ForeignKey("blog_articles.id", ondelete="CASCADE"), nullable=False, index=True)
    media_id: Mapped[int] = mapped_column(ForeignKey("blog_media_assets.id", ondelete="CASCADE"), nullable=False)
    position: Mapped[int] = mapped_column(Integer, default=0, server_default="0", nullable=False)
    caption: Mapped[str | None] = mapped_column(String(300))
    alt_text: Mapped[str | None] = mapped_column(String(300))
    article: Mapped[Article] = relationship(back_populates="media_links")
    media: Mapped[MediaAsset] = relationship(back_populates="article_links")

