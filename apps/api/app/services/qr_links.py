from datetime import datetime

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models.qr_link import QRLink, QRLinkStatus, utc_now
from app.services.security import hmac_sha256, random_secret, verify_hmac
from app.services.tokens import generate_token
from app.services.url_policy import normalize_url


class QRLinkNotFound(LookupError):
    pass


class QRLinkGone(ValueError):
    pass


class ManagementKeyRequired(PermissionError):
    pass


def build_short_url(settings: Settings, token: str) -> str:
    return f"{settings.public_base_url}/r/{token}"


def build_qr_code_url(settings: Settings, token: str) -> str:
    return f"{settings.public_base_url}/api/qr/{token}/image"


def get_link(db: Session, token: str) -> QRLink:
    link = db.query(QRLink).filter(QRLink.token == token).one_or_none()
    if link is None:
        raise QRLinkNotFound(token)
    return link


def create_link(
    db: Session,
    settings: Settings,
    *,
    url: str,
    expires_at: datetime | None = None,
    style: dict | None = None,
) -> tuple[QRLink, str]:
    normalized = normalize_url(url, settings)
    management_key = random_secret(24)
    for _ in range(5):
        token = generate_token(settings.token_length)
        link = QRLink(
            token=token,
            management_key_hash=hmac_sha256(management_key, settings.secret_key),
            original_url=normalized.original_url,
            normalized_url=normalized.normalized_url,
            expires_at=expires_at,
            style=style or {},
        )
        db.add(link)
        try:
            db.commit()
            db.refresh(link)
            return link, management_key
        except IntegrityError:
            db.rollback()
    raise RuntimeError("Unable to allocate a unique token")


def assert_can_mutate(
    link: QRLink,
    settings: Settings,
    management_key: str | None,
) -> None:
    if link.is_deleted():
        raise QRLinkGone(link.token)
    if settings.allow_insecure_token_mutations:
        return
    if not management_key or not verify_hmac(
        management_key, link.management_key_hash, settings.secret_key
    ):
        raise ManagementKeyRequired("Valid management key is required")


def update_link(
    db: Session,
    settings: Settings,
    *,
    token: str,
    url: str | None = None,
    expires_at: datetime | None = None,
    style: dict | None = None,
    management_key: str | None = None,
) -> QRLink:
    link = get_link(db, token)
    assert_can_mutate(link, settings, management_key)
    if url is not None:
        normalized = normalize_url(url, settings)
        link.original_url = normalized.original_url
        link.normalized_url = normalized.normalized_url
    if expires_at is not None:
        link.expires_at = expires_at
    if style is not None:
        link.style = style
    link.updated_at = utc_now()
    db.commit()
    db.refresh(link)
    return link


def soft_delete_link(
    db: Session,
    settings: Settings,
    *,
    token: str,
    management_key: str | None = None,
) -> QRLink:
    link = get_link(db, token)
    if not link.is_deleted():
        assert_can_mutate(link, settings, management_key)
        link.status = QRLinkStatus.deleted
        link.deleted_at = utc_now()
        link.updated_at = utc_now()
        db.commit()
        db.refresh(link)
    return link

