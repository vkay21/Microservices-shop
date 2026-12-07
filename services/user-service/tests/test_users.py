import os

# Use a throwaway SQLite database for tests (set before the app is imported).
os.environ["DATABASE_URL"] = "sqlite:///./test_users.db"
TEST_INTERNAL_SERVICE_TOKEN = "test-internal-service-token-for-unit-tests"
os.environ["INTERNAL_SERVICE_TOKEN"] = TEST_INTERNAL_SERVICE_TOKEN

import pytest
from fastapi.testclient import TestClient

from app.db import Base, engine
from app.main import app


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)


def register(client, email="ana@example.com"):
    return client.post(
        "/users/register",
        json={"email": email, "full_name": "Ana Lee", "password": "secret123"},
    )


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_register_and_duplicate(client):
    r = register(client)
    assert r.status_code == 201
    assert "password" not in r.json() and "password_hash" not in r.json()
    assert register(client).status_code == 409


def test_login_and_me(client):
    register(client)
    r = client.post("/users/login", json={"email": "ana@example.com", "password": "secret123"})
    assert r.status_code == 200
    token = r.json()["access_token"]
    me = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "ana@example.com"


def test_wrong_password(client):
    register(client)
    r = client.post("/users/login", json={"email": "ana@example.com", "password": "nope123"})
    assert r.status_code == 401


def test_bad_token(client):
    r = client.get("/users/me", headers={"Authorization": "Bearer not-a-token"})
    assert r.status_code == 401

def test_get_user_by_id(client):
    user_id = register(client).json()["id"]

    headers = {
        "X-Internal-Service-Token": TEST_INTERNAL_SERVICE_TOKEN
    }

    assert client.get(f"/users/{user_id}", headers=headers).status_code == 200
    assert client.get("/users/9999", headers=headers).status_code == 404

def test_get_user_without_internal_token(client):
    user_id = register(client).json()["id"]

    response = client.get(f"/users/{user_id}")

    assert response.status_code == 401


def test_get_user_with_invalid_internal_token(client):
    user_id = register(client).json()["id"]

    response = client.get(
        f"/users/{user_id}",
        headers={"X-Internal-Service-Token": "wrong-token"},
    )

    assert response.status_code == 401


def test_metrics_exposed(client):
    assert client.get("/metrics").status_code == 200


def test_update_user_profile(client):
    register(client)

    login_response = client.post(
        "/users/login",
        json={"email": "ana@example.com", "password": "secret123"},
    )
    token = login_response.json()["access_token"]

    response = client.put(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"},
        json={"full_name": "Ana Updated"},
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "Ana Updated"
    assert response.json()["email"] == "ana@example.com"


def test_register_invalid_email(client):
    response = client.post(
        "/users/register",
        json={
            "email": "invalid-email",
            "full_name": "Ana Lee",
            "password": "secret123",
        },
    )

    assert response.status_code == 422


def test_register_short_password(client):
    response = client.post(
        "/users/register",
        json={
            "email": "ana@example.com",
            "full_name": "Ana Lee",
            "password": "123",
        },
    )

    assert response.status_code == 422


def test_register_empty_name(client):
    response = client.post(
        "/users/register",
        json={
            "email": "ana@example.com",
            "full_name": "",
            "password": "secret123",
        },
    )

    assert response.status_code == 422


def test_unauthorized_profile_access(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_user_persists_across_database_sessions(client):
    from sqlalchemy import select
    from app.db import SessionLocal
    from app.models import User

    response = register(client, email="persistence@example.com")

    assert response.status_code == 201
    user_id = response.json()["id"]

    # Open a separate database session.
    with SessionLocal() as db:
        saved_user = db.scalar(
            select(User).where(User.id == user_id)
        )

        assert saved_user is not None
        assert saved_user.email == "persistence@example.com"
        assert saved_user.full_name == "Ana Lee"
        assert saved_user.password_hash != "secret123"
