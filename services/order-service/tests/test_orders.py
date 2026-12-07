import os

# Throwaway SQLite database and a test-only secret (set before the app is imported).
os.environ["DATABASE_URL"] = "sqlite:///./test_orders.db"
os.environ.setdefault("JWT_SECRET", "test-only-secret-not-for-production-123456")
os.environ.setdefault(
    "INTERNAL_SERVICE_TOKEN",
    "test-internal-service-token-for-unit-tests",
)

import jwt
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app import clients
from app.db import Base, engine
from app.main import app
from app.security import JWT_ALGORITHM, JWT_SECRET

QUOTE = {
    "restaurant_id": "r1",
    "restaurant_name": "Mama's Kitchen",
    "lines": [
        {"item_id": "jollof", "name": "Jollof Rice", "unit_price": 12.5, "quantity": 2, "line_total": 25.0},
        {"item_id": "suya", "name": "Suya", "unit_price": 8.0, "quantity": 1, "line_total": 8.0},
    ],
    "total": 33.0,
}
ORDER = {"restaurant_id": "r1", "items": [{"item_id": "jollof", "quantity": 2}, {"item_id": "suya", "quantity": 1}]}


def auth(user_id: int) -> dict:
    """A token shaped like the ones the User Service issues."""
    token = jwt.encode({"sub": str(user_id)}, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def client(monkeypatch):
    # The User and Restaurant Services are replaced with fakes, so no other service is needed.
    calls = {"users": [], "quotes": []}
    monkeypatch.setattr(clients, "check_user", lambda uid: calls["users"].append(uid))
    monkeypatch.setattr(clients, "get_quote", lambda rid, items: calls["quotes"].append((rid, items)) or QUOTE)

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        c.calls = calls
        yield c
    Base.metadata.drop_all(bind=engine)


def test_health_and_metrics(client):
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/metrics").status_code == 200


def test_place_order_calls_users_and_restaurants(client):
    r = client.post("/orders", json=ORDER, headers=auth(7))
    assert r.status_code == 201
    order = r.json()
    assert order["user_id"] == 7 and order["status"] == "placed"
    assert float(order["total"]) == 33.0
    assert [i["name"] for i in order["items"]] == ["Jollof Rice", "Suya"]
    assert client.calls["users"] == [7]
    assert client.calls["quotes"][0][0] == "r1"


def test_requires_valid_token(client):
    assert client.post("/orders", json=ORDER).status_code == 401
    bad = {"Authorization": "Bearer not-a-token"}
    assert client.post("/orders", json=ORDER, headers=bad).status_code == 401


def test_bad_input(client):
    r = client.post("/orders", json={"restaurant_id": "r1", "items": []}, headers=auth(1))
    assert r.status_code == 422
    r = client.post("/orders", json={"restaurant_id": "r1", "items": [{"item_id": "x", "quantity": 0}]}, headers=auth(1))
    assert r.status_code == 422


def test_unknown_user(client, monkeypatch):
    def missing(uid):
        raise HTTPException(404, "User not found")

    monkeypatch.setattr(clients, "check_user", missing)
    r = client.post("/orders", json=ORDER, headers=auth(99))
    assert r.status_code == 404 and r.json()["detail"] == "User not found"


def test_restaurant_closed_or_sold_out_is_passed_on(client, monkeypatch):
    def closed(rid, items):
        raise HTTPException(409, "Restaurant is closed")

    monkeypatch.setattr(clients, "get_quote", closed)
    r = client.post("/orders", json=ORDER, headers=auth(1))
    assert r.status_code == 409 and r.json()["detail"] == "Restaurant is closed"
    assert client.get("/orders", headers=auth(1)).json() == []  # nothing saved


def test_other_service_down(client, monkeypatch):
    import httpx

    def down(*args, **kwargs):
        raise httpx.ConnectError("connection refused")

    monkeypatch.undo()  # use the real client functions, with the network call failing
    monkeypatch.setattr(clients.httpx, "get", down)
    r = client.post("/orders", json=ORDER, headers=auth(1))
    assert r.status_code == 503 and "User Service" in r.json()["detail"]


def test_customers_only_see_their_own_orders(client):
    mine = client.post("/orders", json=ORDER, headers=auth(1)).json()
    client.post("/orders", json=ORDER, headers=auth(2))

    listed = client.get("/orders", headers=auth(1)).json()
    assert [o["id"] for o in listed] == [mine["id"]]
    assert client.get(f"/orders/{mine['id']}", headers=auth(1)).status_code == 200
    assert client.get(f"/orders/{mine['id']}", headers=auth(2)).status_code == 404


def test_status_flow(client):
    oid = client.post("/orders", json=ORDER, headers=auth(1)).json()["id"]
    url = f"/orders/{oid}/status"

    assert client.patch(url, json={"status": "delivered"}, headers=auth(1)).status_code == 409  # can't skip steps
    for step in ["preparing", "out_for_delivery", "delivered"]:
        r = client.patch(url, json={"status": step}, headers=auth(1))
        assert r.status_code == 200 and r.json()["status"] == step
    assert client.patch(url, json={"status": "cancelled"}, headers=auth(1)).status_code == 409  # too late


def test_cancel(client):
    oid = client.post("/orders", json=ORDER, headers=auth(1)).json()["id"]
    r = client.patch(f"/orders/{oid}/status", json={"status": "cancelled"}, headers=auth(1))
    assert r.status_code == 200 and r.json()["status"] == "cancelled"
    assert client.patch(f"/orders/{oid}/status", json={"status": "bogus"}, headers=auth(1)).status_code == 422
