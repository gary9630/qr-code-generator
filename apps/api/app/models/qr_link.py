from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import DateTime, Index, String, Text
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from app.db.base import Base


class QRLinkStatus(str, Enum):
    active = "active"
    deleted = "deleted"
    blocked = "blocked"


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class QRLink(Base):
    __tablename__ = "qr_links"
    __table_args__ = (
        Index("ix_qr_links_status_expires", "status", "expires_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    token: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    management_key_hash: Mapped[str | None] = mapped_column(Text, nullable=True)
    original_url: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_url: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[QRLinkStatus] = mapped_column(
        SQLEnum(QRLinkStatus, name="qr_link_status"),
        default=QRLinkStatus.active,
        nullable=False,
    )
    style: Mapped[dict] = mapped_column(JSON().with_variant(JSONB, "postgresql"), default=dict)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    scan_events = relationship("QRScanEvent", back_populates="qr_link", cascade="all, delete-orphan")

    def is_expired(self, now: datetime | None = None) -> bool:
        if self.expires_at is None:
            return False
        current = now or utc_now()
        expires_at = self.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        return current >= expires_at

    def is_deleted(self) -> bool:
        return self.status == QRLinkStatus.deleted or self.deleted_at is not None

