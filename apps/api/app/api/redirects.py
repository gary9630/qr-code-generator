from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

from app.api.deps import DBDep, SettingsDep
from app.models.qr_link import QRLinkStatus
from app.services.analytics import record_scan
from app.services.qr_links import QRLinkNotFound, get_link
from app.services.tokens import is_valid_token

router = APIRouter(tags=["redirects"])


@router.get("/r/{token}")
def redirect_token(token: str, request: Request, db: DBDep, settings: SettingsDep) -> RedirectResponse:
    if not is_valid_token(token):
        raise HTTPException(status_code=404, detail={"code": "not_found", "message": "QR code not found"})
    try:
        link = get_link(db, token)
    except QRLinkNotFound as exc:
        raise HTTPException(
            status_code=404,
            detail={"code": "not_found", "message": "QR code not found"},
        ) from exc
    if link.status == QRLinkStatus.blocked:
        raise HTTPException(status_code=403, detail={"code": "blocked", "message": "QR code is blocked"})
    if link.is_deleted() or link.is_expired():
        raise HTTPException(status_code=410, detail={"code": "gone", "message": "QR code is no longer active"})

    record_scan(
        db,
        settings,
        link=link,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        referer=request.headers.get("referer"),
    )
    response = RedirectResponse(link.normalized_url, status_code=302)
    response.headers["Cache-Control"] = "no-store, max-age=0"
    response.headers["Pragma"] = "no-cache"
    return response

