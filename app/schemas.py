from datetime import datetime
from enum import Enum
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


class DrinkSize(str, Enum):
    small = "small"
    medium = "medium"
    large = "large"


class OrderStatus(str, Enum):
    pending = "pending"
    ready = "ready"
    completed = "completed"


class OrderSort(str, Enum):
    created_at = "created_at"
    drink = "drink"


DrinkName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class OrderCreate(BaseModel):
    drink: DrinkName = Field(description="Название напитка из меню", examples=["Латте"])
    size: DrinkSize = Field(description="Размер порции", examples=["medium"])
    quantity: int = Field(gt=0, description="Количество порций", examples=[2])
    customer_name: str | None = Field(None, examples=["Ирина"])


class OrderUpdate(BaseModel):
    drink: DrinkName | None = Field(None, examples=["Раф"])
    size: DrinkSize | None = Field(None, examples=["large"])
    quantity: int | None = Field(None, gt=0, examples=[2])
    customer_name: str | None = Field(None, examples=["Ирина"])
    status: OrderStatus | None = Field(None, examples=["ready"])


class Order(OrderCreate):
    id: int
    status: OrderStatus
    created_at: datetime


class ServiceInfo(BaseModel):
    app_name: str
    order_count: int
