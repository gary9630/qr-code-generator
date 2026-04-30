from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    public_base_url: str = "http://127.0.0.1:8000"
    database_url: str = "sqlite:///./catqr.db"
    redis_url: str = "redis://redis:6379/0"
    token_length: int = 12
    allow_insecure_token_mutations: bool = True
    url_allow_http: bool = True
    url_blocklist: List[str] = Field(default_factory=lambda: ["localhost", "127.0.0.1"])
    secret_key: str = "dev-secret-change-me"
    ip_hash_secret: str = "dev-ip-hash-secret-change-me"
    admin_seed_email: str = "admin@example.com"
    admin_seed_password: str = "change-me"
    admin_seed_password_hash: str | None = None
    admin_session_cookie_name: str = "catqr_admin_session"
    admin_session_ttl_seconds: int = 60 * 60 * 8
    secure_cookies: bool = False
    auto_create_tables: bool = True

    @field_validator("public_base_url")
    @classmethod
    def strip_public_base_url(cls, value: str) -> str:
        return value.rstrip("/")

    @field_validator("url_blocklist", mode="before")
    @classmethod
    def parse_blocklist(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            return [item.strip().lower() for item in value.split(",") if item.strip()]
        return [item.lower() for item in value]


@lru_cache
def get_settings() -> Settings:
    return Settings()
