import base64
import hashlib
import hmac
import json
import secrets
import time
from dataclasses import dataclass


def random_secret(bytes_count: int = 32) -> str:
    return secrets.token_urlsafe(bytes_count)


def hmac_sha256(value: str, secret: str) -> str:
    return hmac.new(secret.encode("utf-8"), value.encode("utf-8"), hashlib.sha256).hexdigest()


def verify_hmac(value: str, expected_hash: str | None, secret: str) -> bool:
    if not expected_hash:
        return False
    return hmac.compare_digest(hmac_sha256(value, secret), expected_hash)


def hash_password(password: str, *, salt: str | None = None, iterations: int = 390000) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), iterations)
    return f"pbkdf2_sha256${iterations}${salt}${base64.urlsafe_b64encode(digest).decode()}"


def verify_password(password: str, password_hash: str) -> bool:
    try:
        algorithm, iterations_text, salt, digest = password_hash.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        calculated = hash_password(password, salt=salt, iterations=int(iterations_text))
        return hmac.compare_digest(calculated, password_hash)
    except ValueError:
        return False


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def _unb64url(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)


@dataclass(frozen=True)
class SessionPayload:
    admin_id: int
    email: str
    expires_at: int


def create_session_token(admin_id: int, email: str, secret: str, ttl_seconds: int) -> str:
    payload = {
        "admin_id": admin_id,
        "email": email,
        "exp": int(time.time()) + ttl_seconds,
    }
    encoded_payload = _b64url(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signature = hmac_sha256(encoded_payload, secret)
    return f"{encoded_payload}.{signature}"


def parse_session_token(token: str, secret: str) -> SessionPayload | None:
    try:
        encoded_payload, signature = token.split(".", 1)
    except ValueError:
        return None
    if not hmac.compare_digest(hmac_sha256(encoded_payload, secret), signature):
        return None
    try:
        raw = json.loads(_unb64url(encoded_payload))
    except (json.JSONDecodeError, ValueError):
        return None
    if int(raw.get("exp", 0)) < int(time.time()):
        return None
    return SessionPayload(
        admin_id=int(raw["admin_id"]),
        email=str(raw["email"]),
        expires_at=int(raw["exp"]),
    )

