# orders/infrastructure/sql_order_repository.py
from orders.domain.order import Order
from orders.domain.ports import OrderRepository


# Bien : l'adaptateur SQL implémente le port
class SqlOrderRepository(OrderRepository):
    def __init__(self, session) -> None:
        self._session = session

    def save(self, order: Order) -> None:
        self._session.add(order)
