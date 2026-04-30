from datetime import datetime, timezone


def test_admin_summary_requires_login(client):
    response = client.get("/api/admin/analytics/summary")

    assert response.status_code == 401


def test_admin_login_and_summary(client):
    token = client.post("/api/qr/create", json={"url": "https://example.com"}).json()["token"]
    client.get(f"/r/{token}", follow_redirects=False)

    login = client.post(
        "/api/admin/auth/login",
        json={"email": "admin@example.com", "password": "change-me"},
    )
    assert login.status_code == 200
    assert "httponly" in login.headers["set-cookie"].lower()

    me = client.get("/api/admin/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == "admin@example.com"

    summary = client.get("/api/admin/analytics/summary")
    assert summary.status_code == 200
    body = summary.json()
    assert body["total_links"] == 1
    assert body["total_scans"] == 1
    assert body["top_links_by_scan_count"][0]["token"] == token


def test_admin_scans_by_day_returns_range(client):
    token = client.post("/api/qr/create", json={"url": "https://example.com"}).json()["token"]
    client.get(f"/r/{token}", follow_redirects=False)
    client.post("/api/admin/auth/login", json={"email": "admin@example.com", "password": "change-me"})

    today = datetime.now(timezone.utc).date().isoformat()
    response = client.get(f"/api/admin/analytics/scans-by-day?from={today}&to={today}")

    assert response.status_code == 200
    assert response.json() == [{"date": today, "count": 1}]
