from dataclasses import dataclass
from ipaddress import ip_address
from posixpath import normpath
from urllib.parse import quote, unquote, urlsplit, urlunsplit

from app.core.config import Settings


class URLPolicyError(ValueError):
    def __init__(self, code: str, message: str, status_code: int = 422) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code


@dataclass(frozen=True)
class NormalizedURL:
    original_url: str
    normalized_url: str
    host: str


def _normalize_path(path: str) -> str:
    if not path:
        return "/"
    decoded = unquote(path)
    normalized = normpath(decoded)
    if path.endswith("/") and not normalized.endswith("/"):
        normalized += "/"
    if not normalized.startswith("/"):
        normalized = "/" + normalized
    return quote(normalized, safe="/:@!$&'()*+,;=-._~")


def _normalize_host(host: str) -> str:
    host = host.strip().rstrip(".").lower()
    if not host:
        raise URLPolicyError("invalid_host", "URL host is required")
    try:
        return host.encode("idna").decode("ascii")
    except UnicodeError as exc:
        raise URLPolicyError("invalid_host", "URL host is malformed") from exc


def _ensure_host_allowed(host: str, settings: Settings) -> None:
    lower_host = host.lower()
    if lower_host == "localhost" or lower_host.endswith(".localhost"):
        raise URLPolicyError("blocked_host", "Localhost URLs are not allowed", status_code=403)
    if lower_host in settings.url_blocklist:
        raise URLPolicyError("blocked_host", "This host is blocked", status_code=403)
    try:
        parsed_ip = ip_address(lower_host.strip("[]"))
    except ValueError:
        return
    if (
        parsed_ip.is_private
        or parsed_ip.is_loopback
        or parsed_ip.is_link_local
        or parsed_ip.is_multicast
        or parsed_ip.is_unspecified
    ):
        raise URLPolicyError("blocked_host", "Internal IP URLs are not allowed", status_code=403)


def normalize_url(raw_url: str, settings: Settings) -> NormalizedURL:
    original = raw_url
    candidate = raw_url.strip()
    if not candidate:
        raise URLPolicyError("empty_url", "URL is required")
    if "\r" in candidate or "\n" in candidate:
        raise URLPolicyError("invalid_url", "URL cannot contain line breaks")
    if "://" not in candidate:
        first_segment = candidate.split("/", 1)[0]
        if ":" in first_segment:
            raise URLPolicyError("invalid_scheme", "Only http and https URLs are allowed")
        candidate = f"https://{candidate}"

    parsed = urlsplit(candidate)
    scheme = parsed.scheme.lower()
    if scheme not in {"http", "https"}:
        raise URLPolicyError("invalid_scheme", "Only http and https URLs are allowed")
    if scheme == "http" and not settings.url_allow_http:
        raise URLPolicyError("http_not_allowed", "HTTP URLs are not allowed", status_code=403)
    if parsed.username or parsed.password:
        raise URLPolicyError("userinfo_not_allowed", "Credentials in URLs are not allowed")
    if parsed.hostname is None:
        raise URLPolicyError("invalid_host", "URL host is required")

    host = _normalize_host(parsed.hostname)
    _ensure_host_allowed(host, settings)

    port = parsed.port
    netloc = host
    if port is not None and not ((scheme == "http" and port == 80) or (scheme == "https" and port == 443)):
        netloc = f"{host}:{port}"

    path = _normalize_path(parsed.path)
    normalized = urlunsplit((scheme, netloc, path, parsed.query, parsed.fragment))
    return NormalizedURL(original_url=original, normalized_url=normalized, host=host)
