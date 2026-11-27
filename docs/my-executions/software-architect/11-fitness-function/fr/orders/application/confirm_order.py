from orders.domain.order import Order
from orders.domain.ports import OrderRepository


# Exemple : le cas d'usage reçoit le port, il ne sait pas quelle base est derrière
def confirm_order(order: Order, repository: OrderRepository) -> None:
    order.confirm()
    repository.save(order)
