from orders.application.confirm_order import confirm_order
from orders.domain.order import Order
from orders.domain.ports import OrderRepository


# Exemple : le point d'entrée HTTP appelle le cas d'usage
def post_confirm(order_id: str, repository: OrderRepository) -> dict:
    order = Order(order_id)
    confirm_order(order, repository)
    return {"order_id": order.order_id, "status": order.status}
