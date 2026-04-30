from datetime import date, datetime

from pydantic import BaseModel


class AdminLoginRequest(BaseModel):
    email: str
    password: str


class AdminUserResponse(BaseModel):
    id: int
    email: str
    last_login_at: datetime | None = None


class AdminLoginResponse(BaseModel):
    user: AdminUserResponse


class TopLinkResponse(BaseModel):
    token: str
    normalized_url: str
    scan_count: int


class AdminSummaryResponse(BaseModel):
    total_links: int
    active_links: int
    deleted_links: int
    expired_links: int
    total_scans: int
    scans_today: int
    top_links_by_scan_count: list[TopLinkResponse]


class AdminScanByDayResponse(BaseModel):
    date: date
    count: int


class AdminQRLinkItem(BaseModel):
    token: str
    normalized_url: str
    status: str
    expires_at: datetime | None
    created_at: datetime
    updated_at: datetime


class AdminQRListResponse(BaseModel):
    items: list[AdminQRLinkItem]
    total: int
    page: int
    page_size: int

