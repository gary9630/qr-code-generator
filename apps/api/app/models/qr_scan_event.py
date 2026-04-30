from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.qr_link import utc_now


class QRScanEvent(Base):
    __tablename__ = "qr_scan_events"
    __table_args__ = (
        Index("ix_qr_scan_events_link_time", "qr_link_id", "scanned_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    qr_link_id: Mapped[int] = mapped_column(ForeignKey("qr_links.id"), nullable=False)
    scanned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    ip_hash: Mapped[str | None] = mapped_column(Text, nullable=True)
    user_agent: Mapped[str | None] = mapped_column(Text, nullable=True)
    referer: Mapped[str | None] = mapped_column(Text, nullable=True)

    qr_link = relationship("QRLink", back_populates="scan_events")

