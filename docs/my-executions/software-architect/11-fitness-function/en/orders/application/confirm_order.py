from orders.domain.order import Order
from orders.domain.ports import OrderRepository


# Example: the use case receives the port, it does not know which database is behind it
def confirm_order(order: Order, repository: OrderRepository) -> None:
    order.confirm()
    repository.save(order)
