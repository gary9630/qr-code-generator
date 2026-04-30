from datetime import date, datetime, time, timezone

from sqlalchemy import desc, func, or_
from sqlalchemy.orm import Session

from app.models.qr_link import QRLink, QRLinkStatus
from app.models.qr_scan_event import QRScanEvent
from app.services.analytics import fill_day_gaps, utc_today


def _start_of_day(day: date) -> datetime:
    return datetime.combine(day, time.min, tzinfo=timezone.utc)


def summary(db: Session) -> dict:
    today_start = _start_of_day(utc_today())
    total_links = db.query(func.count(QRLink.id)).scalar() or 0
    active_links = db.query(func.count(QRLink.id)).filter(QRLink.status == QRLinkStatus.active).scalar() or 0
    deleted_links = (
        db.query(func.count(QRLink.id)).filter(QRLink.status == QRLinkStatus.deleted).scalar() or 0
    )
    expired_links = (
        db.query(func.count(QRLink.id))
        .filter(QRLink.expires_at.is_not(None), QRLink.expires_at <= datetime.now(timezone.utc))
        .scalar()
        or 0
    )
    total_scans = db.query(func.count(QRScanEvent.id)).scalar() or 0
    scans_today = (
        db.query(func.count(QRScanEvent.id)).filter(QRScanEvent.scanned_at >= today_start).scalar() or 0
    )
    top_rows = (
        db.query(QRLink.token, QRLink.normalized_url, func.count(QRScanEvent.id).label("scan_count"))
        .outerjoin(QRScanEvent, QRScanEvent.qr_link_id == QRLink.id)
        .group_by(QRLink.id)
        .order_by(desc("scan_count"), QRLink.created_at.desc())
        .limit(10)
        .all()
    )
    return {
        "total_links": int(total_links),
        "active_links": int(active_links),
        "deleted_links": int(deleted_links),
        "expired_links": int(expired_links),
        "total_scans": int(total_scans),
        "scans_today": int(scans_today),
        "top_links_by_scan_count": [
            {"token": token, "normalized_url": normalized_url, "scan_count": int(scan_count)}
            for token, normalized_url, scan_count in top_rows
        ],
    }


def scans_by_day(db: Session, start: date, end: date) -> list[dict]:
    rows = (
        db.query(func.date(QRScanEvent.scanned_at), func.count(QRScanEvent.id))
        .filter(QRScanEvent.scanned_at >= _start_of_day(start))
        .filter(QRScanEvent.scanned_at < _start_of_day(date.fromordinal(end.toordinal() + 1)))
        .group_by(func.date(QRScanEvent.scanned_at))
        .order_by(func.date(QRScanEvent.scanned_at))
        .all()
    )
    converted = [(date.fromisoformat(str(day)), int(count)) for day, count in rows]
    return fill_day_gaps(converted, start, end)


def list_qr_links(
    db: Session,
    *,
    status: QRLinkStatus | None,
    search: str | None,
    page: int,
    page_size: int,
) -> dict:
    query = db.query(QRLink)
    if status is not None:
        query = query.filter(QRLink.status == status)
    if search:
        pattern = f"%{search}%"
        query = query.filter(or_(QRLink.token.ilike(pattern), QRLink.normalized_url.ilike(pattern)))
    total = query.count()
    rows = (
        query.order_by(QRLink.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return {
        "items": rows,
        "total": total,
        "page": page,
        "page_size": page_size,
    }

