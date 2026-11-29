from datetime import datetime, timezone

from .exceptions import OrderAlreadyCompletedError, OrderNotFoundError
from .repository import OrderRepository
from .schemas import Order, OrderCreate, OrderSort, OrderStatus, OrderUpdate


class OrderService:
    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository

    def create_order(self, payload: OrderCreate) -> Order:
        order = Order(
            **payload.model_dump(),
            id=self._repository.next_id(),
            status=OrderStatus.pending,
            created_at=datetime.now(timezone.utc),
        )
        return self._repository.add(order)

    def get_order(self, order_id: int) -> Order:
        order = self._repository.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(order_id)
        return order

    def list_orders(
        self, status: OrderStatus | None, sort_by: OrderSort, limit: int, offset: int
    ) -> list[Order]:
        orders = self._repository.get_all()
        if status is not None:
            orders = [order for order in orders if order.status == status]
        orders.sort(key=lambda order: getattr(order, sort_by.value))
        return orders[offset : offset + limit]

    def count_orders(self) -> int:
        return len(self._repository.get_all())

    def _check_editable(self, order_id: int) -> None:
        if self.get_order(order_id).status == OrderStatus.completed:
            raise OrderAlreadyCompletedError(order_id)

    def update_order(self, order_id: int, payload: OrderUpdate) -> Order:
        self._check_editable(order_id)
        changes = payload.model_dump(exclude_unset=True, exclude_none=True)
        updated = self._repository.update(order_id, changes)
        if updated is None:
            raise OrderNotFoundError(order_id)
        return updated

    def delete_order(self, order_id: int) -> None:
        self._check_editable(order_id)
        if not self._repository.delete(order_id):
            raise OrderNotFoundError(order_id)
