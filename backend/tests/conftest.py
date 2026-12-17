from datetime import date, time, timedelta
import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_app, db
from app.models import Event, User


@pytest.fixture
def app():
    app = create_app({"TESTING": True, "SECRET_KEY": "test-secret", "JWT_SECRET_KEY": "test-jwt-secret", "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app): return app.test_client()


@pytest.fixture
def accounts(app, client):
    client.post("/api/auth/signup", json={"name": "Regular", "email": "user@example.com", "password": "StrongPass123"})
    user = User.query.filter_by(email="user@example.com").first()
    admin = User(name="Admin", email="admin@example.com", role="ADMIN"); admin.set_password("StrongPass123")
    db.session.add(admin); db.session.commit()
    user_token = client.post("/api/auth/login", json={"email": "user@example.com", "password": "StrongPass123"}).json["access_token"]
    admin_token = client.post("/api/auth/login", json={"email": "admin@example.com", "password": "StrongPass123"}).json["access_token"]
    return {"user": {"Authorization": f"Bearer {user_token}"}, "admin": {"Authorization": f"Bearer {admin_token}"}}


@pytest.fixture
def event_payload():
    return {"title": "Gathering", "description": "Community event", "category": "Community", "venue": "Hall", "event_date": (date.today() + timedelta(days=10)).isoformat(), "event_time": "18:30", "capacity": 1}


@pytest.fixture
def make_event(app, client, accounts, event_payload):
    response = client.post("/api/events", json=event_payload, headers=accounts["admin"])
    return response.json["event"]["id"]
