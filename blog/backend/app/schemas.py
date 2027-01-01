from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CategoryPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    slug: str
    description: str | None = None


class ArticleListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    slug: str
    excerpt: str
    cover_image_url: str | None = None
    cover_image_alt: str | None = None
    published_at: datetime | None = None
    reading_time_minutes: int
    category: CategoryPublic | None = None


class ArticleDetail(ArticleListItem):
    content: str
    seo_title: str | None = None
    seo_description: str | None = None
    canonical_url: str | None = None
    tags: list[str] = Field(default_factory=list)


class PaginatedArticles(BaseModel):
    items: list[ArticleListItem]
    page: int
    page_size: int
    total: int
    pages: int
