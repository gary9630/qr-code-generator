from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.db.session import get_db
from app.models.admin_user import AdminUser
from app.services.admin_auth import admin_from_session


SettingsDep = Annotated[Settings, Depends(get_settings)]
DBDep = Annotated[Session, Depends(get_db)]


def get_management_key(request: Request) -> str | None:
    return request.headers.get("X-QR-Management-Key")


def get_current_admin(
    db: DBDep,
    settings: SettingsDep,
    session_cookie: Annotated[str | None, Cookie(alias="catqr_admin_session")] = None,
) -> AdminUser:
    user = admin_from_session(db, settings, session_cookie)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "admin_auth_required", "message": "Admin authentication required"},
        )
    return user

