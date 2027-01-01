from sqlalchemy import create_engine
from sqlalchemy.orm import configure_mappers, Session

from app.db import Base
from app.models import AdminUser, Article, ArticleMedia, Category, MediaAsset, Tag


def test_blog_schema_creates_in_isolated_sqlite_database():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    assert {
        "blog_admin_users", "blog_articles", "blog_categories", "blog_tags",
        "blog_article_tags", "blog_media_assets", "blog_article_media", "blog_audit_logs",
    }.issubset(Base.metadata.tables)
    configure_mappers()
    with Session(engine) as db:
        admin = AdminUser(email="admin@example.test", password_hash="hash", display_name="Admin")
        category = Category(name="Ta’lim", slug="talim")
        db.add_all([admin, category])
        db.flush()
        article = Article(title="Test maqola", slug="test-maqola", excerpt="Sinov uchun qisqa tavsif", content="<p>Matn</p>", author=admin, category=category)
        image = MediaAsset(original_filename="cover.png", storage_key="unique.png", public_url="/media/unique.png", mime_type="image/png", size_bytes=128)
        db.add_all([article, image])
        db.flush()
        article.media_links.append(ArticleMedia(media=image, position=0, alt_text="Sinov rasmi"))
        db.commit()
        assert article.media_links[0].media.public_url == "/media/unique.png"
    engine.dispose()
