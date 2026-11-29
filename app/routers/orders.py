from fastapi import APIRouter, Response

from ..dependencies import PaginationDep, ServiceDep
from ..schemas import Order, OrderCreate, OrderSort, OrderStatus, OrderUpdate

router = APIRouter(prefix="/orders", tags=["Заказы"])


@router.post("", status_code=201, summary="Создать заказ", response_model=Order)
def create_order(payload: OrderCreate, service: ServiceDep) -> Order:
    return service.create_order(payload)


@router.get("", summary="Список заказов", response_model=list[Order])
def list_orders(
    service: ServiceDep,
    pagination: PaginationDep,
    status: OrderStatus | None = None,
    sort_by: OrderSort = OrderSort.created_at,
) -> list[Order]:
    return service.list_orders(status, sort_by, pagination.limit, pagination.offset)


@router.get("/{order_id}", summary="Получить заказ", response_model=Order)
def get_order(order_id: int, service: ServiceDep) -> Order:
    return service.get_order(order_id)


@router.patch("/{order_id}", summary="Изменить заказ", response_model=Order)
def update_order(order_id: int, payload: OrderUpdate, service: ServiceDep) -> Order:
    return service.update_order(order_id, payload)


@router.delete("/{order_id}", status_code=204, summary="Отменить заказ")
def delete_order(order_id: int, service: ServiceDep) -> Response:
    service.delete_order(order_id)
    return Response(status_code=204)
