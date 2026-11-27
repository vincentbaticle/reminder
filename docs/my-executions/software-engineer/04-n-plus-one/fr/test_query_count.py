import pytest
from factories import create_orders
from orders_page_join import orders_page


# Bien : une connexion qui compte les requêtes, pour le test
class CountingConnection:
    def __init__(self, conn) -> None:
        self._conn = conn
        self.queries = 0

    # Bien : chaque appel est compté puis transmis à la vraie connexion
    def execute(self, *args, **kwargs):
        self.queries += 1
        return self._conn.execute(*args, **kwargs)


# Bien : le nombre de requêtes reste le même avec 5 et 50 commandes
@pytest.mark.parametrize("orders_count", [5, 50])
def test_orders_page_uses_a_constant_number_of_queries(db, orders_count):
    create_orders(db, count=orders_count, items_per_order=3)
    conn = CountingConnection(db)

    page = orders_page(conn)

    assert len(page) == orders_count
    assert conn.queries == 1
