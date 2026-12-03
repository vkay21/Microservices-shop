import os

# Use an in-memory MongoDB (mongomock) for tests, set before the app is imported.
os.environ["MONGO_URL"] = "mongomock://"

import pytest
from fastapi.testclient import TestClient

from app.db import restaurants
from app.main import app


@pytest.fixture()
def client():
    restaurants.delete_many({})
    with TestClient(app) as c:
        yield c
    restaurants.delete_many({})


def create(client, name="Mama's Kitchen", cuisine="Nigerian", is_open=True):
    return client.post(
        "/restaurants",
        json={
            "name": name,
            "cuisine": cuisine,
            "address": "12 King St",
            "is_open": is_open,
            "menu": [
                {"name": "Jollof Rice", "price": 12.50},
                {"name": "Suya", "price": 8.00},
            ],
        },
    )


def test_create_and_filter(client):
    assert create(client).status_code == 201
    create(client, name="Sakura", cuisine="Japanese", is_open=False)

    assert len(client.get("/restaurants").json()) == 2
    nigerian = client.get("/restaurants", params={"cuisine": "nigerian"}).json()
    assert [r["name"] for r in nigerian] == ["Mama's Kitchen"]
    open_now = client.get("/restaurants", params={"open": "true"}).json()
    assert [r["name"] for r in open_now] == ["Mama's Kitchen"]


def test_get_one_with_menu(client):
    rid = create(client).json()["id"]
    r = client.get(f"/restaurants/{rid}")
    assert r.status_code == 200
    assert [m["name"] for m in r.json()["menu"]] == ["Jollof Rice", "Suya"]


def test_bad_input(client):
    r = client.post("/restaurants", json={"name": "", "cuisine": "Thai"})
    assert r.status_code == 422
    rid = create(client).json()["id"]
    r = client.post(f"/restaurants/{rid}/menu", json={"name": "Free Lunch", "price": 0})
    assert r.status_code == 422


def test_menu_add_and_edit(client):
    rid = create(client).json()["id"]
    item = client.post(f"/restaurants/{rid}/menu", json={"name": "Puff Puff", "price": 4.00}).json()

    r = client.patch(f"/restaurants/{rid}/menu/{item['id']}", json={"price": 5.25, "available": False})
    assert r.status_code == 200
    assert r.json()["price"] == 5.25 and r.json()["available"] is False

    menu = client.get(f"/restaurants/{rid}").json()["menu"]
    assert len(menu) == 3


def test_quote_totals(client):
    body = create(client).json()
    rid, jollof, suya = body["id"], body["menu"][0]["id"], body["menu"][1]["id"]

    r = client.post(
        f"/restaurants/{rid}/quote",
        json={"items": [{"item_id": jollof, "quantity": 2}, {"item_id": suya, "quantity": 1}]},
    )
    assert r.status_code == 200
    q = r.json()
    assert q["restaurant_name"] == "Mama's Kitchen"
    assert [l["line_total"] for l in q["lines"]] == [25.0, 8.0]
    assert q["total"] == 33.0


def test_quote_sold_out_and_closed(client):
    body = create(client).json()
    rid, jollof = body["id"], body["menu"][0]["id"]

    client.patch(f"/restaurants/{rid}/menu/{jollof}", json={"available": False})
    r = client.post(f"/restaurants/{rid}/quote", json={"items": [{"item_id": jollof, "quantity": 1}]})
    assert r.status_code == 409 and "sold out" in r.json()["detail"]

    client.patch(f"/restaurants/{rid}", json={"is_open": False})
    r = client.post(f"/restaurants/{rid}/quote", json={"items": [{"item_id": jollof, "quantity": 1}]})
    assert r.status_code == 409 and "closed" in r.json()["detail"]


def test_unknown_ids(client):
    rid = create(client).json()["id"]
    assert client.get("/restaurants/not-an-id").status_code == 404
    assert client.get("/restaurants/64b000000000000000000000").status_code == 404
    assert client.patch(f"/restaurants/{rid}/menu/nope", json={"price": 1}).status_code == 404
    r = client.post(f"/restaurants/{rid}/quote", json={"items": [{"item_id": "nope", "quantity": 1}]})
    assert r.status_code == 400


def test_delete(client):
    rid = create(client).json()["id"]
    assert client.delete(f"/restaurants/{rid}").status_code == 204
    assert client.get(f"/restaurants/{rid}").status_code == 404


def test_health_and_metrics(client):
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/metrics").status_code == 200
