from datetime import datetime, timezone
from enum import Enum
from functools import lru_cache
from itertools import count
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Response
from pydantic import BaseModel, Field, StringConstraints
from pydantic_settings import BaseSettings, SettingsConfigDict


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


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Учёт заказов кофейни"
    default_page_size: int = Field(10, ge=1)
    max_page_size: int = Field(50, ge=1)


@lru_cache
def get_settings() -> Settings:
    return Settings()


SettingsDep = Annotated[Settings, Depends(get_settings)]
orders: dict[int, Order] = {}
order_ids = count(1)

app = FastAPI(
    title="Учёт заказов кофейни",
    description="Бариста может создать заказ, изменить его статус и посмотреть очередь.",
    version="1.0.0",
)


def find_order(order_id: int) -> Order:
    order = orders.get(order_id)
    if order is None:
        raise HTTPException(404, f"Заказ с id={order_id} не найден")
    return order


@app.get("/", tags=["Сервис"], summary="Приветствие")
def welcome(settings: SettingsDep) -> dict[str, str]:
    return {"message": f"Добро пожаловать! {settings.app_name}"}


@app.get(
    "/info", tags=["Сервис"], summary="Информация о сервисе", response_model=ServiceInfo
)
def info(settings: SettingsDep) -> ServiceInfo:
    return ServiceInfo(app_name=settings.app_name, order_count=len(orders))


@app.post(
    "/orders",
    status_code=201,
    tags=["Заказы"],
    summary="Создать заказ",
    response_model=Order,
)
def create_order(payload: OrderCreate) -> Order:
    order = Order(
        **payload.model_dump(),
        id=next(order_ids),
        status=OrderStatus.pending,
        created_at=datetime.now(timezone.utc),
    )
    orders[order.id] = order
    return order


@app.get(
    "/orders", tags=["Заказы"], summary="Список заказов", response_model=list[Order]
)
def list_orders(
    settings: SettingsDep,
    status: OrderStatus | None = None,
    sort_by: OrderSort = OrderSort.created_at,
    limit: Annotated[int | None, Query(ge=1)] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Order]:
    if limit is not None and limit > settings.max_page_size:
        raise HTTPException(422, f"limit не должен превышать {settings.max_page_size}")
    size = (
        min(settings.default_page_size, settings.max_page_size)
        if limit is None
        else limit
    )
    found = [
        order for order in orders.values() if status is None or order.status == status
    ]
    found.sort(key=lambda order: getattr(order, sort_by.value))
    return found[offset : offset + size]


@app.get(
    "/orders/{order_id}",
    tags=["Заказы"],
    summary="Получить заказ",
    response_model=Order,
)
def get_order(order_id: int) -> Order:
    return find_order(order_id)


@app.patch(
    "/orders/{order_id}",
    tags=["Заказы"],
    summary="Изменить заказ",
    response_model=Order,
)
def update_order(order_id: int, payload: OrderUpdate) -> Order:
    order = find_order(order_id)
    changes = payload.model_dump(exclude_unset=True, exclude_none=True)
    updated = order.model_copy(update=changes)
    orders[order_id] = updated
    return updated


@app.delete(
    "/orders/{order_id}", status_code=204, tags=["Заказы"], summary="Отменить заказ"
)
def delete_order(order_id: int) -> Response:
    find_order(order_id)
    del orders[order_id]
    return Response(status_code=204)
