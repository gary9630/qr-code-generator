from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.api.deps import DBDep, SettingsDep, get_current_admin
from app.models.admin_user import AdminUser
from app.schemas.admin import AdminLoginRequest, AdminLoginResponse, AdminUserResponse
from app.services.admin_auth import authenticate_admin, issue_admin_session

router = APIRouter(prefix="/api/admin/auth", tags=["admin-auth"])


def to_admin_user_response(user: AdminUser) -> AdminUserResponse:
    return AdminUserResponse(id=user.id, email=user.email, last_login_at=user.last_login_at)


@router.post("/login", response_model=AdminLoginResponse)
def admin_login(payload: AdminLoginRequest, response: Response, db: DBDep, settings: SettingsDep):
    user = authenticate_admin(db, payload.email.lower(), payload.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "invalid_credentials", "message": "Invalid email or password"},
        )
    token = issue_admin_session(user, settings)
    response.set_cookie(
        settings.admin_session_cookie_name,
        token,
        httponly=True,
        secure=settings.secure_cookies,
        samesite="lax",
        max_age=settings.admin_session_ttl_seconds,
    )
    return AdminLoginResponse(user=to_admin_user_response(user))


@router.post("/logout")
def admin_logout(response: Response, settings: SettingsDep) -> dict:
    response.delete_cookie(settings.admin_session_cookie_name)
    return {"ok": True}


@router.get("/me", response_model=AdminUserResponse)
def admin_me(user: AdminUser = Depends(get_current_admin)) -> AdminUserResponse:
    return to_admin_user_response(user)

