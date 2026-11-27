import pytest
from factories import create_orders
from orders_page_join import orders_page


# Good: a connection that counts queries, for the test
class CountingConnection:
    def __init__(self, conn) -> None:
        self._conn = conn
        self.queries = 0

    # Good: each call is counted then passed on to the real connection
    def execute(self, *args, **kwargs):
        self.queries += 1
        return self._conn.execute(*args, **kwargs)


# Good: the number of queries stays the same with 5 and 50 orders
@pytest.mark.parametrize("orders_count", [5, 50])
def test_orders_page_uses_a_constant_number_of_queries(db, orders_count):
    create_orders(db, count=orders_count, items_per_order=3)
    conn = CountingConnection(db)

    page = orders_page(conn)

    assert len(page) == orders_count
    assert conn.queries == 1
