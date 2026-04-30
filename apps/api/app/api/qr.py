from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.api.deps import DBDep, SettingsDep, get_management_key
from app.models.qr_link import QRLink
from app.schemas.qr import (
    CreateQRRequest,
    DeleteQRResponse,
    QRAnalyticsResponse,
    QRResponse,
    UpdateQRRequest,
)
from app.services.analytics import analytics_for_link
from app.services.qr_image import generate_qr_png
from app.services.qr_links import (
    ManagementKeyRequired,
    QRLinkGone,
    QRLinkNotFound,
    build_qr_code_url,
    build_short_url,
    create_link,
    get_link,
    soft_delete_link,
    update_link,
)

router = APIRouter(prefix="/api/qr", tags=["qr"])


def to_qr_response(
    settings,
    link: QRLink,
    *,
    management_key: str | None = None,
) -> QRResponse:
    return QRResponse(
        token=link.token,
        short_url=build_short_url(settings, link.token),
        qr_code_url=build_qr_code_url(settings, link.token),
        original_url=link.original_url,
        normalized_url=link.normalized_url,
        status=link.status.value,
        expires_at=link.expires_at,
        created_at=link.created_at,
        updated_at=link.updated_at,
        style=link.style or {},
        management_key=management_key,
    )


def _http_for_domain_error(exc: Exception) -> HTTPException:
    if isinstance(exc, QRLinkNotFound):
        return HTTPException(status_code=404, detail={"code": "not_found", "message": "QR code not found"})
    if isinstance(exc, QRLinkGone):
        return HTTPException(status_code=410, detail={"code": "gone", "message": "QR code is deleted"})
    if isinstance(exc, ManagementKeyRequired):
        return HTTPException(
            status_code=403,
            detail={"code": "management_key_required", "message": "Valid management key is required"},
        )
    return HTTPException(status_code=500, detail={"code": "server_error", "message": "Unexpected error"})


@router.post("/create", response_model=QRResponse)
def create_qr(payload: CreateQRRequest, db: DBDep, settings: SettingsDep) -> QRResponse:
    link, management_key = create_link(
        db,
        settings,
        url=payload.url,
        expires_at=payload.expires_at,
        style=payload.style.model_dump(),
    )
    return to_qr_response(settings, link, management_key=management_key)


@router.get("/{token}", response_model=QRResponse)
def get_qr(token: str, db: DBDep, settings: SettingsDep) -> QRResponse:
    try:
        link = get_link(db, token)
    except QRLinkNotFound as exc:
        raise _http_for_domain_error(exc) from exc
    return to_qr_response(settings, link)


@router.patch("/{token}", response_model=QRResponse)
def update_qr(
    token: str,
    payload: UpdateQRRequest,
    db: DBDep,
    settings: SettingsDep,
    management_key: str | None = Depends(get_management_key),
) -> QRResponse:
    try:
        link = update_link(
            db,
            settings,
            token=token,
            url=payload.url,
            expires_at=payload.expires_at,
            style=payload.style.model_dump() if payload.style is not None else None,
            management_key=management_key,
        )
    except (QRLinkNotFound, QRLinkGone, ManagementKeyRequired) as exc:
        raise _http_for_domain_error(exc) from exc
    return to_qr_response(settings, link)


@router.delete("/{token}", response_model=DeleteQRResponse)
def delete_qr(
    token: str,
    db: DBDep,
    settings: SettingsDep,
    management_key: str | None = Depends(get_management_key),
) -> DeleteQRResponse:
    try:
        link = soft_delete_link(db, settings, token=token, management_key=management_key)
    except (QRLinkNotFound, QRLinkGone, ManagementKeyRequired) as exc:
        raise _http_for_domain_error(exc) from exc
    return DeleteQRResponse(token=link.token, status=link.status.value)


@router.get("/{token}/image")
def qr_image(token: str, db: DBDep, settings: SettingsDep) -> Response:
    try:
        link = get_link(db, token)
    except QRLinkNotFound as exc:
        raise _http_for_domain_error(exc) from exc
    png = generate_qr_png(build_short_url(settings, link.token), link.style or {})
    return Response(
        content=png,
        media_type="image/png",
        headers={
            "Cache-Control": "public, max-age=31536000, immutable",
            "ETag": f'W/"{link.token}-{hash(str(link.style))}"',
        },
    )


@router.get("/{token}/analytics", response_model=QRAnalyticsResponse)
def qr_analytics(token: str, db: DBDep) -> QRAnalyticsResponse:
    try:
        link = get_link(db, token)
    except QRLinkNotFound as exc:
        raise _http_for_domain_error(exc) from exc
    return QRAnalyticsResponse(**analytics_for_link(db, link))

