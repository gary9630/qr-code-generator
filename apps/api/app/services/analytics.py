from collections import defaultdict
from datetime import date, datetime, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models.qr_link import QRLink
from app.models.qr_scan_event import QRScanEvent
from app.services.security import hmac_sha256


def record_scan(
    db: Session,
    settings: Settings,
    *,
    link: QRLink,
    ip_address: str | None,
    user_agent: str | None,
    referer: str | None,
) -> QRScanEvent:
    event = QRScanEvent(
        qr_link_id=link.id,
        ip_hash=hmac_sha256(ip_address or "", settings.ip_hash_secret) if ip_address else None,
        user_agent=user_agent,
        referer=referer,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def scans_by_day(db: Session, link: QRLink) -> list[dict]:
    rows = (
        db.query(func.date(QRScanEvent.scanned_at), func.count(QRScanEvent.id))
        .filter(QRScanEvent.qr_link_id == link.id)
        .group_by(func.date(QRScanEvent.scanned_at))
        .order_by(func.date(QRScanEvent.scanned_at))
        .all()
    )
    return [{"date": str(day), "count": count} for day, count in rows]


def analytics_for_link(db: Session, link: QRLink) -> dict:
    total = db.query(func.count(QRScanEvent.id)).filter(QRScanEvent.qr_link_id == link.id).scalar()
    return {
        "token": link.token,
        "total_scans": int(total or 0),
        "scans_by_day": scans_by_day(db, link),
    }


def fill_day_gaps(rows: list[tuple[date, int]], start: date, end: date) -> list[dict]:
    counts = defaultdict(int, {day: count for day, count in rows})
    output = []
    current = start
    while current <= end:
        output.append({"date": current.isoformat(), "count": int(counts[current])})
        current = date.fromordinal(current.toordinal() + 1)
    return output


def utc_today() -> date:
    return datetime.now(timezone.utc).date()

