from app.core.config import Settings


def test_default_public_base_url_uses_ipv4_loopback(monkeypatch):
    monkeypatch.delenv("PUBLIC_BASE_URL", raising=False)

    settings = Settings(_env_file=None)

    assert settings.public_base_url == "http://127.0.0.1:8000"
