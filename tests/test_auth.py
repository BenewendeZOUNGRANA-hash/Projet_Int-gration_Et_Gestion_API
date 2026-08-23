def test_register_success(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "new@biblio.test", "username": "newuser", "password": "password123"},
    )
    assert resp.status_code == 201
    assert resp.get_json()["email"] == "new@biblio.test"


def test_register_duplicate_email(client, member_user):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "member@biblio.test", "username": "other", "password": "password123"},
    )
    assert resp.status_code == 409


def test_register_invalid_payload(client):
    resp = client.post("/api/v1/auth/register", json={"email": "bad-email"})
    assert resp.status_code == 422


def test_login_success(client, member_user):
    resp = client.post(
        "/api/v1/auth/login", json={"email": "member@biblio.test", "password": "password123"}
    )
    assert resp.status_code == 200
    assert "access_token" in resp.get_json()
    assert "refresh_token" in resp.get_json()


def test_login_wrong_password(client, member_user):
    resp = client.post(
        "/api/v1/auth/login", json={"email": "member@biblio.test", "password": "wrong"}
    )
    assert resp.status_code == 401


def test_me_requires_token(client):
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401


def test_me_with_token(client, member_headers):
    resp = client.get("/api/v1/auth/me", headers=member_headers)
    assert resp.status_code == 200
    assert resp.get_json()["email"] == "member@biblio.test"
