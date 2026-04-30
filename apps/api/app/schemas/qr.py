from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class QRStyle(BaseModel):
    theme: str = Field(default="cat", pattern="^(classic|cat)$")
    foreground: str = "#1f2937"
    background: str = "#fff7ed"
    accent: str = "#f97316"


class CreateQRRequest(BaseModel):
    url: str
    expires_at: datetime | None = None
    style: QRStyle = Field(default_factory=QRStyle)


class UpdateQRRequest(BaseModel):
    url: str | None = None
    expires_at: datetime | None = None
    style: QRStyle | None = None


class QRResponse(BaseModel):
    token: str
    short_url: str
    qr_code_url: str
    original_url: str
    normalized_url: str
    status: str
    expires_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
    style: dict[str, Any]
    management_key: str | None = None


class DeleteQRResponse(BaseModel):
    token: str
    status: str


class ScanByDay(BaseModel):
    date: str
    count: int


class QRAnalyticsResponse(BaseModel):
    token: str
    total_scans: int
    scans_by_day: list[ScanByDay]

