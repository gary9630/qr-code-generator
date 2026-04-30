from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.api import admin_analytics, admin_auth, qr, redirects
from app.core.config import get_settings
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models import AdminUser, QRLink, QRScanEvent
from app.services.admin_auth import seed_admin
from app.services.url_policy import URLPolicyError

_models = (AdminUser, QRLink, QRScanEvent)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    if settings.auto_create_tables:
        Base.metadata.create_all(bind=engine)
        with SessionLocal() as db:
            seed_admin(db, settings)
    yield


app = FastAPI(
    title="CatQR API",
    version="0.1.0",
    description="Dynamic QR code generator with redirects, analytics, and admin dashboard APIs.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(URLPolicyError)
async def url_policy_exception_handler(request: Request, exc: URLPolicyError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": {"code": exc.code, "message": exc.message}},
    )


@app.exception_handler(RequestValidationError)
async def request_validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    first_error = exc.errors()[0] if exc.errors() else {}
    location = ".".join(str(part) for part in first_error.get("loc", []) if part != "body")
    message = first_error.get("msg", "Request validation failed")
    readable = f"{location}: {message}" if location else message
    return JSONResponse(
        status_code=422,
        content={"detail": {"code": "validation_error", "message": readable}},
    )


@app.get("/health/live")
def live() -> dict:
    return {"status": "ok"}


@app.get("/health/ready")
def ready() -> dict:
    with engine.connect() as connection:
        connection.execute(text("select 1"))
    return {"status": "ready"}


app.include_router(qr.router)
app.include_router(redirects.router)
app.include_router(admin_auth.router)
app.include_router(admin_analytics.router)
