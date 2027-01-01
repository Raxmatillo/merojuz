from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Meroj Blog API"
    app_env: str = "development"
    api_v1_prefix: str = "/api/v1"
    database_url: str | None = None
    cors_origins: str = "http://localhost:3000"
    jwt_secret: str = "development-only-change-this-secret-before-deploy"
    jwt_expire_minutes: int = 30
    cookie_secure: bool = False
    media_root: str = "./var/media"
    media_public_base_url: str = ""
    max_image_upload_bytes: int = 12 * 1024 * 1024
    max_video_upload_bytes: int = 100 * 1024 * 1024

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
