from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models.admin_user import AdminUser
from app.services.security import (
    create_session_token,
    hash_password,
    parse_session_token,
    verify_password,
)


def seed_admin(db: Session, settings: Settings) -> None:
    existing = db.query(AdminUser).filter(AdminUser.email == settings.admin_seed_email).one_or_none()
    if existing is not None:
        return
    password_hash = settings.admin_seed_password_hash or hash_password(settings.admin_seed_password)
    db.add(AdminUser(email=settings.admin_seed_email, password_hash=password_hash))
    db.commit()


def authenticate_admin(db: Session, email: str, password: str) -> AdminUser | None:
    user = db.query(AdminUser).filter(AdminUser.email == email.lower()).one_or_none()
    if user is None or not user.is_active:
        return None
    if not verify_password(password, user.password_hash):
        return None
    user.last_login_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(user)
    return user


def issue_admin_session(user: AdminUser, settings: Settings) -> str:
    return create_session_token(
        user.id,
        user.email,
        settings.secret_key,
        settings.admin_session_ttl_seconds,
    )


def admin_from_session(db: Session, settings: Settings, token: str | None) -> AdminUser | None:
    if not token:
        return None
    payload = parse_session_token(token, settings.secret_key)
    if payload is None:
        return None
    user = db.get(AdminUser, payload.admin_id)
    if user is None or not user.is_active:
        return None
    return user

