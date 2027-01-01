from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.auth import router as auth_router
from app.admin import router as admin_router
from app.config import get_settings
from app.db import get_engine
from app.public import router as public_router

settings = get_settings()
if settings.app_env == "production" and settings.jwt_secret == "development-only-change-this-secret-before-deploy":
    raise RuntimeError("JWT_SECRET must be configured before production startup")

media_dir = Path(settings.media_root).resolve()
media_dir.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title=settings.app_name,
    version="0.3.0",
    docs_url="/docs" if settings.app_env != "production" else None,
    redoc_url=None,
)

origins = [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-CSRF-Token"],
)
app.include_router(public_router, prefix=settings.api_v1_prefix)
app.include_router(auth_router, prefix=settings.api_v1_prefix)
app.include_router(admin_router, prefix=settings.api_v1_prefix)
app.mount("/media", StaticFiles(directory=str(media_dir)), name="blog-media")


@app.get(f"{settings.api_v1_prefix}/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "meroj-blog-api"}


@app.get(f"{settings.api_v1_prefix}/ready", tags=["health"])
def readiness_check() -> dict[str, str]:
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database is not ready") from exc
    return {"status": "ready", "database": "connected"}
