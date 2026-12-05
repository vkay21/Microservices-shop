import logging
from contextlib import asynccontextmanager
from decimal import Decimal

import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from prometheus_fastapi_instrumentator import Instrumentator
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from . import clients, models, schemas, security
from .db import Base, engine, get_db

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s order-service %(message)s")
log = logging.getLogger(__name__)

# Which status changes are allowed: placed -> preparing -> out_for_delivery -> delivered.
# An order can only be cancelled before it leaves the restaurant.
ALLOWED_STATUS_CHANGES = {
    "placed": {"preparing", "cancelled"},
    "preparing": {"out_for_delivery", "cancelled"},
    "out_for_delivery": {"delivered"},
    "delivered": set(),
    "cancelled": set(),
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)  # create tables on startup
    log.info("database tables ready")
    yield


app = FastAPI(title="Order Service", version="1.0.0", lifespan=lifespan)
Instrumentator().instrument(app).expose(app)  # exposes /metrics for Prometheus
bearer = HTTPBearer()


def current_user_id(creds: HTTPAuthorizationCredentials = Depends(bearer)) -> int:
    try:
        return security.decode_token(creds.credentials)
    except jwt.PyJWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")


def own_order(order_id: int, user_id: int, db: Session) -> models.Order:
    order = db.get(models.Order, order_id)
    if not order or order.user_id != user_id:  # never reveal other customers' orders
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Order not found")
    return order


@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "service": "order-service"}


@app.post("/orders", response_model=schemas.OrderOut, status_code=status.HTTP_201_CREATED)
def place_order(
    body: schemas.OrderCreate,
    user_id: int = Depends(current_user_id),
    db: Session = Depends(get_db),
):
    # 1. Ask the User Service: does this customer exist?
    clients.check_user(user_id)
    # 2. Ask the Restaurant Service: is it open, are the dishes available, what does it cost?
    quote = clients.get_quote(body.restaurant_id, [i.model_dump() for i in body.items])
    # 3. Save the order in our own database.
    order = models.Order(
        user_id=user_id,
        restaurant_id=quote["restaurant_id"],
        restaurant_name=quote["restaurant_name"],
        total=Decimal(str(quote["total"])),
        items=[
            models.OrderItem(
                item_id=line["item_id"],
                name=line["name"],
                unit_price=Decimal(str(line["unit_price"])),
                quantity=line["quantity"],
                line_total=Decimal(str(line["line_total"])),
            )
            for line in quote["lines"]
        ],
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    log.info("order id=%s placed by user id=%s total=%s", order.id, user_id, order.total)
    return order


@app.get("/orders", response_model=list[schemas.OrderOut])
def my_orders(user_id: int = Depends(current_user_id), db: Session = Depends(get_db)):
    stmt = select(models.Order).where(models.Order.user_id == user_id).order_by(models.Order.id.desc())
    return db.scalars(stmt).all()


@app.get("/orders/{order_id}", response_model=schemas.OrderOut)
def get_order(order_id: int, user_id: int = Depends(current_user_id), db: Session = Depends(get_db)):
    return own_order(order_id, user_id, db)


@app.patch("/orders/{order_id}/status", response_model=schemas.OrderOut)
def update_status(
    order_id: int,
    body: schemas.StatusUpdate,
    user_id: int = Depends(current_user_id),
    db: Session = Depends(get_db),
):
    order = own_order(order_id, user_id, db)
    if body.status not in ALLOWED_STATUS_CHANGES[order.status]:
        raise HTTPException(
            status.HTTP_409_CONFLICT, f"Cannot change order from {order.status} to {body.status}"
        )
    order.status = body.status
    db.commit()
    db.refresh(order)
    log.info("order id=%s status=%s", order.id, order.status)
    return order
