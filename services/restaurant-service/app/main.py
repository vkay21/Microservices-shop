import logging
import re
import uuid
from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import FastAPI, HTTPException, Response, status
from prometheus_fastapi_instrumentator import Instrumentator

from . import schemas
from .db import client, restaurants

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s restaurant-service %(message)s")
log = logging.getLogger(__name__)

app = FastAPI(title="Restaurant Service", version="1.0.0")
Instrumentator().instrument(app).expose(app)  # exposes /metrics for Prometheus


# ---------- helpers ----------

def to_out(doc: dict) -> dict:
    """Turn a MongoDB document into the API shape (ObjectId -> string id)."""
    return {
        "id": str(doc["_id"]),
        "name": doc["name"],
        "cuisine": doc["cuisine"],
        "address": doc.get("address", ""),
        "is_open": doc["is_open"],
        "menu": doc.get("menu", []),
        "created_at": doc["created_at"],
    }


def new_menu_item(item: schemas.MenuItemCreate) -> dict:
    return {"id": uuid.uuid4().hex[:12], **item.model_dump()}


def find_restaurant(restaurant_id: str) -> dict:
    try:
        oid = ObjectId(restaurant_id)
    except (InvalidId, TypeError):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Restaurant not found")
    doc = restaurants.find_one({"_id": oid})
    if not doc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Restaurant not found")
    return doc


# ---------- endpoints ----------

@app.get("/health")
def health():
    client.admin.command("ping")
    return {"status": "ok", "service": "restaurant-service"}


@app.post("/restaurants", response_model=schemas.RestaurantOut, status_code=status.HTTP_201_CREATED)
def create_restaurant(body: schemas.RestaurantCreate):
    doc = body.model_dump(exclude={"menu"})
    doc["menu"] = [new_menu_item(m) for m in body.menu]
    doc["created_at"] = datetime.now(timezone.utc)
    result = restaurants.insert_one(doc)
    doc["_id"] = result.inserted_id
    log.info("created restaurant id=%s", result.inserted_id)
    return to_out(doc)


@app.get("/restaurants", response_model=list[schemas.RestaurantOut])
def list_restaurants(cuisine: str | None = None, open: bool | None = None):
    query: dict = {}
    if cuisine:
        query["cuisine"] = {"$regex": f"^{re.escape(cuisine)}$", "$options": "i"}
    if open is not None:
        query["is_open"] = open
    return [to_out(d) for d in restaurants.find(query).sort("name")]


@app.get("/restaurants/{restaurant_id}", response_model=schemas.RestaurantOut)
def get_restaurant(restaurant_id: str):
    return to_out(find_restaurant(restaurant_id))


@app.patch("/restaurants/{restaurant_id}", response_model=schemas.RestaurantOut)
def update_restaurant(restaurant_id: str, body: schemas.RestaurantUpdate):
    doc = find_restaurant(restaurant_id)
    changes = body.model_dump(exclude_none=True)
    if changes:
        restaurants.update_one({"_id": doc["_id"]}, {"$set": changes})
    return to_out(restaurants.find_one({"_id": doc["_id"]}))


@app.delete("/restaurants/{restaurant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_restaurant(restaurant_id: str):
    doc = find_restaurant(restaurant_id)
    restaurants.delete_one({"_id": doc["_id"]})
    log.info("deleted restaurant id=%s", doc["_id"])
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post(
    "/restaurants/{restaurant_id}/menu",
    response_model=schemas.MenuItemOut,
    status_code=status.HTTP_201_CREATED,
)
def add_menu_item(restaurant_id: str, body: schemas.MenuItemCreate):
    doc = find_restaurant(restaurant_id)
    item = new_menu_item(body)
    restaurants.update_one({"_id": doc["_id"]}, {"$push": {"menu": item}})
    return item


@app.patch("/restaurants/{restaurant_id}/menu/{item_id}", response_model=schemas.MenuItemOut)
def update_menu_item(restaurant_id: str, item_id: str, body: schemas.MenuItemUpdate):
    doc = find_restaurant(restaurant_id)
    item = next((m for m in doc.get("menu", []) if m["id"] == item_id), None)
    if not item:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Menu item not found")
    item.update(body.model_dump(exclude_none=True))
    restaurants.update_one({"_id": doc["_id"]}, {"$set": {"menu": doc["menu"]}})
    return item


@app.post("/restaurants/{restaurant_id}/quote", response_model=schemas.QuoteOut)
def quote(restaurant_id: str, body: schemas.QuoteRequest):
    """Price an order. Called by the Order Service before it saves an order."""
    doc = find_restaurant(restaurant_id)
    if not doc["is_open"]:
        raise HTTPException(status.HTTP_409_CONFLICT, "Restaurant is closed")

    menu = {m["id"]: m for m in doc.get("menu", [])}
    lines = []
    for line in body.items:
        item = menu.get(line.item_id)
        if not item:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Unknown menu item {line.item_id}")
        if not item["available"]:
            raise HTTPException(status.HTTP_409_CONFLICT, f"{item['name']} is sold out")
        lines.append({
            "item_id": item["id"],
            "name": item["name"],
            "unit_price": item["price"],
            "quantity": line.quantity,
            "line_total": round(item["price"] * line.quantity, 2),
        })

    total = round(sum(l["line_total"] for l in lines), 2)
    return {"restaurant_id": str(doc["_id"]), "restaurant_name": doc["name"], "lines": lines, "total": total}
