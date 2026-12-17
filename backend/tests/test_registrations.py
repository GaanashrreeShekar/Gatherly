def test_register_duplicate_full_cancel_and_ownership(client, accounts, make_event):
    first = client.post(f"/api/registrations/events/{make_event}", headers=accounts["user"])
    assert first.status_code == 201
    reg_id = first.json["registration"]["id"]
    assert client.post(f"/api/registrations/events/{make_event}", headers=accounts["user"]).status_code == 409
    assert client.get("/api/registrations", headers=accounts["user"]).json["registrations"]
    assert client.delete(f"/api/registrations/{reg_id}", headers=accounts["admin"]).status_code == 403
    assert client.delete(f"/api/registrations/{reg_id}", headers=accounts["user"]).status_code == 200
    assert client.post(f"/api/registrations/events/{make_event}", headers=accounts["user"]).status_code == 201


def test_event_capacity(client, accounts, app, make_event):
    from app import db
    from app.models import User
    other = User(name="Other", email="other@example.com"); other.set_password("StrongPass123")
    db.session.add(other); db.session.commit()
    token = client.post("/api/auth/login", json={"email": "other@example.com", "password": "StrongPass123"}).json["access_token"]
    assert client.post(f"/api/registrations/events/{make_event}", headers={"Authorization": f"Bearer {token}"}).status_code == 201
    assert client.post(f"/api/registrations/events/{make_event}", headers=accounts["user"]).status_code == 409
