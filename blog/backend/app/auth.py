import hmac
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.security import HTTPBearer
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.models import AdminUser
from app.security import create_access_token, decode_access_token, new_csrf_token, verify_password

router = APIRouter(prefix="/admin/auth", tags=["admin authentication"])
_bearer = HTTPBearer(auto_error=False)
ACCESS_COOKIE = "meroj_blog_session"
CSRF_COOKIE = "meroj_blog_csrf"


class LoginInput(BaseModel):
    email: EmailStr
    password: str


class AdminProfile(BaseModel):
    id: int
    email: str
    display_name: str


@router.post("/login", response_model=AdminProfile)
def login(payload: LoginInput, response: Response, db: Session = Depends(get_db)):
    admin = db.scalar(select(AdminUser).where(AdminUser.email == str(payload.email).lower()))
    if admin is None or not admin.is_active or not verify_password(payload.password, admin.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Email yoki parol noto‘g‘ri")

    admin.last_login_at = datetime.now(timezone.utc)
    db.commit()
    settings = get_settings()
    response.set_cookie(ACCESS_COOKIE, create_access_token(admin.id), httponly=True, secure=settings.cookie_secure, samesite="lax", max_age=settings.jwt_expire_minutes * 60, path="/")
    response.set_cookie(CSRF_COOKIE, new_csrf_token(), httponly=False, secure=settings.cookie_secure, samesite="lax", max_age=settings.jwt_expire_minutes * 60, path="/")
    return AdminProfile(id=admin.id, email=admin.email, display_name=admin.display_name)


def get_current_admin(request: Request, db: Session = Depends(get_db)) -> AdminUser:
    token = request.cookies.get(ACCESS_COOKIE)
    admin_id = decode_access_token(token) if token else None
    if admin_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Autentifikatsiya talab qilinadi")
    admin = db.get(AdminUser, admin_id)
    if admin is None or not admin.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Admin hisobi faol emas")
    return admin


def require_csrf(request: Request) -> None:
    cookie_token = request.cookies.get(CSRF_COOKIE, "")
    header_token = request.headers.get("X-CSRF-Token", "")
    if not cookie_token or not header_token or not hmac.compare_digest(cookie_token, header_token):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="CSRF tekshiruvi muvaffaqiyatsiz")


@router.get("/me", response_model=AdminProfile)
def me(admin: AdminUser = Depends(get_current_admin)):
    return AdminProfile(id=admin.id, email=admin.email, display_name=admin.display_name)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response, request: Request, admin: AdminUser = Depends(get_current_admin)):
    require_csrf(request)
    response.delete_cookie(ACCESS_COOKIE, path="/")
    response.delete_cookie(CSRF_COOKIE, path="/")
    return response
