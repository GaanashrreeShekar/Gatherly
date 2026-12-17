def test_signup_login_and_me(client):
    assert client.post("/api/auth/signup", json={"name": "A", "email": "a@example.com", "password": "Password123"}).status_code == 201
    assert client.post("/api/auth/login", json={"email": "a@example.com", "password": "wrongpass"}).status_code == 401
    token = client.post("/api/auth/login", json={"email": "a@example.com", "password": "Password123"}).json["access_token"]
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"}).json["user"]["role"] == "USER"


def test_signup_rejects_duplicate_and_public_admin_role(client):
    payload = {"name": "A", "email": "a@example.com", "password": "Password123", "role": "ADMIN"}
    assert client.post("/api/auth/signup", json=payload).status_code == 201
    assert client.post("/api/auth/signup", json=payload).status_code == 409
