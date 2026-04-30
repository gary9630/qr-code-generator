import pytest

from app.core.config import Settings
from app.services.url_policy import URLPolicyError, normalize_url


def settings(**overrides):
    defaults = {
        "secret_key": "test",
        "ip_hash_secret": "ip",
        "url_allow_http": True,
        "url_blocklist": ["blocked.example"],
    }
    defaults.update(overrides)
    return Settings(**defaults)


def test_normalizes_host_case_default_port_and_missing_path():
    result = normalize_url("https://Example.COM:443", settings())

    assert result.normalized_url == "https://example.com/"
    assert result.host == "example.com"


def test_adds_https_scheme_when_missing():
    result = normalize_url("example.com/path", settings())

    assert result.normalized_url == "https://example.com/path"


def test_rejects_dangerous_scheme():
    with pytest.raises(URLPolicyError) as exc:
        normalize_url("javascript:alert(1)", settings())

    assert exc.value.code == "invalid_scheme"


def test_rejects_localhost_and_private_ip():
    with pytest.raises(URLPolicyError):
        normalize_url("http://localhost:8000", settings())

    with pytest.raises(URLPolicyError):
        normalize_url("http://192.168.1.10", settings())


def test_can_reject_http_in_production_policy():
    with pytest.raises(URLPolicyError) as exc:
        normalize_url("http://example.com", settings(url_allow_http=False))

    assert exc.value.status_code == 403

