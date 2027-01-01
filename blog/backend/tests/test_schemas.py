import pytest
from pydantic import ValidationError

from app.schemas import ArticleWrite


def payload(**overrides):
    values = {
        "title": "Sinov maqolasi",
        "slug": "sinov-maqolasi",
        "excerpt": "Bu test uchun qisqa tavsif matni.",
        "content": "<p>Sinov matni</p>",
    }
    values.update(overrides)
    return values


def test_article_write_accepts_youtube_and_gallery():
    article = ArticleWrite(**payload(youtube_url="https://youtu.be/abcdefghijk", gallery_media_ids=[1, 2], tags=["ta’lim", "ta’lim"]))
    assert article.youtube_url == "https://youtu.be/abcdefghijk"
    assert article.gallery_media_ids == [1, 2]
    assert article.tags == ["ta’lim"]


@pytest.mark.parametrize("url", ["http://youtube.com/watch?v=abcdefghijk", "https://evil.example/video", "javascript:alert(1)"])
def test_article_write_rejects_non_https_or_non_youtube_urls(url):
    with pytest.raises(ValidationError):
        ArticleWrite(**payload(youtube_url=url))


def test_article_slug_must_be_canonical_ascii_slug():
    with pytest.raises(ValidationError):
        ArticleWrite(**payload(slug="Sinov maqolasi"))
