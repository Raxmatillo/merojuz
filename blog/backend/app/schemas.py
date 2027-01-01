from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator
from urllib.parse import urlparse


class CategoryPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    slug: str
    description: str | None = None


class TagPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    slug: str


class ArticleListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    slug: str
    excerpt: str
    cover_image_url: str | None = None
    cover_image_alt: str | None = None
    published_at: datetime | None = None
    updated_at: datetime | None = None
    reading_time_minutes: int
    view_count: int = 0
    status: str = "published"
    category: CategoryPublic | None = None


class MediaPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    public_url: str
    mime_type: str
    alt_text: str | None = None


class ArticleMediaPublic(BaseModel):
    position: int
    caption: str | None = None
    alt_text: str | None = None
    media: MediaPublic


class ArticleDetail(ArticleListItem):
    content: str
    seo_title: str | None = None
    seo_description: str | None = None
    canonical_url: str | None = None
    youtube_url: str | None = None
    gallery: list[ArticleMediaPublic] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)


class PaginatedArticles(BaseModel):
    items: list[ArticleListItem]
    page: int
    page_size: int
    total: int
    pages: int


class ArticleWrite(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    slug: str = Field(min_length=3, max_length=200, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    excerpt: str = Field(min_length=10, max_length=320)
    content: str = Field(min_length=1)
    category_id: int | None = None
    cover_image_url: str | None = Field(default=None, max_length=1000)
    cover_image_alt: str | None = Field(default=None, max_length=300)
    seo_title: str | None = Field(default=None, max_length=180)
    seo_description: str | None = Field(default=None, max_length=320)
    canonical_url: str | None = Field(default=None, max_length=1000)
    youtube_url: str | None = Field(default=None, max_length=500)
    gallery_media_ids: list[int] = Field(default_factory=list, max_length=40)
    reading_time_minutes: int = Field(default=1, ge=1, le=180)
    tags: list[str] = Field(default_factory=list, max_length=20)

    @field_validator("youtube_url")
    @classmethod
    def validate_youtube_url(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        parsed = urlparse(value.strip())
        if parsed.scheme != "https" or parsed.hostname not in {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}:
            raise ValueError("Only HTTPS YouTube URLs are allowed")
        return value.strip()

    @field_validator("tags")
    @classmethod
    def clean_tags(cls, values: list[str]) -> list[str]:
        cleaned = list(dict.fromkeys(value.strip() for value in values if value.strip()))
        if any(len(value) > 60 for value in cleaned):
            raise ValueError("Tag names must be 60 characters or fewer")
        return cleaned


class ArticleStatusUpdate(BaseModel):
    status: str = Field(pattern=r"^(draft|published|archived)$")


class CategoryWrite(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    slug: str = Field(min_length=2, max_length=120, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    description: str | None = Field(default=None, max_length=300)
