from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

OrderStatus = Literal["placed", "preparing", "out_for_delivery", "delivered", "cancelled"]


class OrderItemIn(BaseModel):
    item_id: str = Field(min_length=1, max_length=64)
    quantity: int = Field(ge=1, le=100)


class OrderCreate(BaseModel):
    restaurant_id: str = Field(min_length=1, max_length=64)
    items: list[OrderItemIn] = Field(min_length=1)


class StatusUpdate(BaseModel):
    status: OrderStatus


class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    item_id: str
    name: str
    unit_price: Decimal
    quantity: int
    line_total: Decimal


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    restaurant_id: str
    restaurant_name: str
    status: OrderStatus
    total: Decimal
    created_at: datetime
    items: list[OrderItemOut]
