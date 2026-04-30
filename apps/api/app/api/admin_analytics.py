from datetime import date

from fastapi import APIRouter, Depends, Query

from app.api.deps import DBDep, get_current_admin
from app.models.qr_link import QRLinkStatus
from app.schemas.admin import AdminQRListResponse, AdminSummaryResponse
from app.schemas.qr import QRAnalyticsResponse
from app.services.admin_analytics import list_qr_links, scans_by_day, summary
from app.services.analytics import analytics_for_link
from app.services.qr_links import get_link

router = APIRouter(prefix="/api/admin", tags=["admin-analytics"])


@router.get("/analytics/summary", response_model=AdminSummaryResponse)
def admin_summary(db: DBDep, _=Depends(get_current_admin)) -> AdminSummaryResponse:
    return AdminSummaryResponse(**summary(db))


@router.get("/analytics/scans-by-day")
def admin_scans_by_day(
    db: DBDep,
    start: date = Query(alias="from"),
    end: date = Query(alias="to"),
    _=Depends(get_current_admin),
) -> list[dict]:
    return scans_by_day(db, start, end)


@router.get("/qr", response_model=AdminQRListResponse)
def admin_qr_list(
    db: DBDep,
    status_filter: QRLinkStatus | None = Query(default=None, alias="status"),
    search: str | None = None,
    page: int = 1,
    page_size: int = 25,
    _=Depends(get_current_admin),
) -> AdminQRListResponse:
    return AdminQRListResponse(**list_qr_links(db, status=status_filter, search=search, page=page, page_size=page_size))


@router.get("/qr/{token}/analytics", response_model=QRAnalyticsResponse)
def admin_qr_analytics(token: str, db: DBDep, _=Depends(get_current_admin)) -> QRAnalyticsResponse:
    return QRAnalyticsResponse(**analytics_for_link(db, get_link(db, token)))

