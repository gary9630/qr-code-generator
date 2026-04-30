from app.db.session import SessionLocal
from app.models.qr_link import QRLink


def test_create_get_update_delete_and_redirect_flow(client):
    create_response = client.post("/api/qr/create", json={"url": "https://example.com"})
    assert create_response.status_code == 200
    created = create_response.json()
    token = created["token"]
    assert created["short_url"].endswith(f"/r/{token}")
    assert created["qr_code_url"].endswith(f"/api/qr/{token}/image")
    assert created["management_key"]

    redirect_response = client.get(f"/r/{token}", follow_redirects=False)
    assert redirect_response.status_code == 302
    assert redirect_response.headers["location"] == "https://example.com/"

    info_response = client.get(f"/api/qr/{token}")
    assert info_response.status_code == 200
    assert info_response.json()["normalized_url"] == "https://example.com/"

    update_response = client.patch(f"/api/qr/{token}", json={"url": "https://new-url.com"})
    assert update_response.status_code == 200
    assert update_response.json()["normalized_url"] == "https://new-url.com/"

    redirect_after_update = client.get(f"/r/{token}", follow_redirects=False)
    assert redirect_after_update.headers["location"] == "https://new-url.com/"

    analytics_response = client.get(f"/api/qr/{token}/analytics")
    assert analytics_response.status_code == 200
    assert analytics_response.json()["total_scans"] == 2

    delete_response = client.delete(f"/api/qr/{token}")
    assert delete_response.status_code == 200
    assert delete_response.json()["status"] == "deleted"

    redirect_after_delete = client.get(f"/r/{token}", follow_redirects=False)
    assert redirect_after_delete.status_code == 410

    missing_response = client.get("/r/INVALID", follow_redirects=False)
    assert missing_response.status_code == 404


def test_qr_image_returns_png(client):
    token = client.post("/api/qr/create", json={"url": "https://example.com"}).json()["token"]

    response = client.get(f"/api/qr/{token}/image")

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.content.startswith(b"\x89PNG")


def test_production_mode_requires_management_key(client, monkeypatch):
    token = client.post("/api/qr/create", json={"url": "https://example.com"}).json()["token"]
    with SessionLocal() as db:
        management_hash = db.query(QRLink).filter(QRLink.token == token).one().management_key_hash
    assert management_hash

    from app.core.config import get_settings

    settings = get_settings()
    monkeypatch.setattr(settings, "allow_insecure_token_mutations", False)

    response = client.patch(f"/api/qr/{token}", json={"url": "https://new-url.com"})

    assert response.status_code == 403


def test_validation_errors_return_readable_messages(client):
    token = client.post("/api/qr/create", json={"url": "https://example.com"}).json()["token"]

    response = client.patch(f"/api/qr/{token}", json=None)

    assert response.status_code == 422
    assert response.json()["detail"]["code"] == "validation_error"
    assert response.json()["detail"]["message"]
