from orders.application.confirm_order import confirm_order
from orders.domain.order import Order
from orders.infrastructure.sql_order_repository import SqlOrderRepository


# Example: an in-memory repository that honors the port, without a database
class InMemoryOrderRepository:
    def __init__(self) -> None:
        self.saved: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self.saved[order.order_id] = order


# Example: a fake session that keeps what is added to it
class FakeSession:
    def __init__(self) -> None:
        self.added: list[Order] = []

    def add(self, order: Order) -> None:
        self.added.append(order)


# Good: the use case is tested without a database thanks to the port
def test_use_case_runs_without_a_database():
    repository = InMemoryOrderRepository()
    confirm_order(Order("o-42"), repository)
    assert repository.saved["o-42"].status == "confirmed"


# Good: the SQL adapter provides the same port
def test_sql_adapter_saves_through_the_session():
    session = FakeSession()
    confirm_order(Order("o-43"), SqlOrderRepository(session))
    assert [order.order_id for order in session.added] == ["o-43"]
