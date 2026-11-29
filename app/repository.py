from itertools import count

from .schemas import Order


class OrderRepository:
    def __init__(self) -> None:
        self._orders: list[Order] = []
        self._ids = count(1)

    def next_id(self) -> int:
        return next(self._ids)

    def get_all(self) -> list[Order]:
        return self._orders.copy()

    def get_by_id(self, order_id: int) -> Order | None:
        return next((order for order in self._orders if order.id == order_id), None)

    def add(self, order: Order) -> Order:
        self._orders.append(order)
        return order

    def update(self, order_id: int, update_data: dict) -> Order | None:
        for position, order in enumerate(self._orders):
            if order.id == order_id:
                updated = order.model_copy(update=update_data)
                self._orders[position] = updated
                return updated
        return None

    def delete(self, order_id: int) -> bool:
        for position, order in enumerate(self._orders):
            if order.id == order_id:
                del self._orders[position]
                return True
        return False
