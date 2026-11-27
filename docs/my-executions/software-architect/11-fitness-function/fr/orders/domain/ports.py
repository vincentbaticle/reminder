# orders/domain/ports.py
from typing import Protocol

from orders.domain.order import Order


# Bien : le port, ce dont le domaine a besoin
class OrderRepository(Protocol):
    def save(self, order: Order) -> None: ...


