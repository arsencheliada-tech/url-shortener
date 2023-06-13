from datetime import datetime, timedelta, timezone


def create(client, **payload):
    payload.setdefault("url", "https://example.com/page")
    return client.post("/api/links", json=payload)


def test_create_generates_code(client):
    response = create(client)
    assert response.status_code == 201
    body = response.json()
    assert len(body["code"]) == 6
    assert body["short_url"].endswith("/" + body["code"])
    assert body["clicks"] == 0


def test_custom_alias_and_conflict(client):
    assert create(client, alias="my-link").status_code == 201
    assert create(client, alias="my-link").status_code == 409


def test_reserved_alias_is_rejected(client):
    assert create(client, alias="api").status_code == 409


def test_invalid_url_is_rejected(client):
    assert create(client, url="not a url").status_code == 422


def test_redirect_counts_clicks(client):
    code = create(client).json()["code"]
    response = client.get(f"/{code}", headers={"referer": "https://t.me"}, follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "https://example.com/page"
    client.get(f"/{code}", follow_redirects=False)

    stats = client.get(f"/api/links/{code}/stats").json()
    assert stats["clicks"] == 2
    assert sum(day["clicks"] for day in stats["daily"]) == 2
    assert ["https://t.me", 1] in stats["top_referrers"]


def test_expired_link_returns_410(client):
    past = (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat()
    code = create(client, expires_at=past).json()["code"]
    assert client.get(f"/{code}", follow_redirects=False).status_code == 410


def test_qr_is_png(client):
    code = create(client).json()["code"]
    response = client.get(f"/api/links/{code}/qr")
    assert response.status_code == 200
    assert response.content.startswith(b"\x89PNG")


def test_list_and_delete(client):
    code = create(client).json()["code"]
    assert [link["code"] for link in client.get("/api/links").json()] == [code]
    assert client.delete(f"/api/links/{code}").status_code == 204
    assert client.get(f"/{code}", follow_redirects=False).status_code == 404
