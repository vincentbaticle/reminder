from orders.application.confirm_order import confirm_order
from orders.domain.order import Order
from orders.infrastructure.sql_order_repository import SqlOrderRepository


# Exemple : un dépôt en mémoire qui respecte le port, sans base
class InMemoryOrderRepository:
    def __init__(self) -> None:
        self.saved: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self.saved[order.order_id] = order


# Exemple : une fausse session qui garde ce qu'on lui ajoute
class FakeSession:
    def __init__(self) -> None:
        self.added: list[Order] = []

    def add(self, order: Order) -> None:
        self.added.append(order)


# Bien : le cas d'usage se teste sans base grâce au port
def test_use_case_runs_without_a_database():
    repository = InMemoryOrderRepository()
    confirm_order(Order("o-42"), repository)
    assert repository.saved["o-42"].status == "confirmed"


# Bien : l'adaptateur SQL fournit le même port
def test_sql_adapter_saves_through_the_session():
    session = FakeSession()
    confirm_order(Order("o-43"), SqlOrderRepository(session))
    assert [order.order_id for order in session.added] == ["o-43"]
