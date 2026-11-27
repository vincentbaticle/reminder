# orders/domain/ports.py
from typing import Protocol

from orders.domain.order import Order


# Good: the port, what the domain needs
class OrderRepository(Protocol):
    def save(self, order: Order) -> None: ...


