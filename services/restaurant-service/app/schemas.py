from datetime import datetime

from pydantic import BaseModel, Field


class MenuItemCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    price: float = Field(gt=0, le=10000)
    available: bool = True


class MenuItemUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    price: float | None = Field(default=None, gt=0, le=10000)
    available: bool | None = None


class MenuItemOut(BaseModel):
    id: str
    name: str
    price: float
    available: bool


class RestaurantCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    cuisine: str = Field(min_length=1, max_length=100)
    address: str = Field(default="", max_length=500)
    is_open: bool = True
    menu: list[MenuItemCreate] = []


class RestaurantUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    cuisine: str | None = Field(default=None, min_length=1, max_length=100)
    address: str | None = Field(default=None, max_length=500)
    is_open: bool | None = None


class RestaurantOut(BaseModel):
    id: str
    name: str
    cuisine: str
    address: str
    is_open: bool
    menu: list[MenuItemOut]
    created_at: datetime


class QuoteItem(BaseModel):
    item_id: str
    quantity: int = Field(ge=1, le=100)


class QuoteRequest(BaseModel):
    items: list[QuoteItem] = Field(min_length=1)


class QuoteLine(BaseModel):
    item_id: str
    name: str
    unit_price: float
    quantity: int
    line_total: float


class QuoteOut(BaseModel):
    restaurant_id: str
    restaurant_name: str
    lines: list[QuoteLine]
    total: float
