import orders_page_batched
import orders_page_join
import orders_page_n_plus_one
import pytest
from factories import create_orders
from test_query_count import CountingConnection

VERSIONS = {
    "n_plus_one": orders_page_n_plus_one.orders_page,
    "join": orders_page_join.orders_page,
    "batched": orders_page_batched.orders_page,
}


# Exemple : l'ancienne version coûte 1 + 2 x N requêtes, soit 11 puis 101
@pytest.mark.parametrize(("orders_count", "expected_queries"), [(5, 11), (50, 101)])
def test_the_old_version_grows_with_the_page(db, orders_count, expected_queries):
    create_orders(db, count=orders_count, items_per_order=3)
    conn = CountingConnection(db)

    VERSIONS["n_plus_one"](conn)

    assert conn.queries == expected_queries


# Exemple : l'option B reste à trois requêtes, quelle que soit la taille de la page
@pytest.mark.parametrize("orders_count", [5, 50])
def test_the_batched_version_uses_three_queries(db, orders_count):
    create_orders(db, count=orders_count, items_per_order=3)
    conn = CountingConnection(db)

    VERSIONS["batched"](conn)

    assert conn.queries == 3


# Bien : les trois versions renvoient la même page, et une commande sans article affiche 0
def test_all_versions_return_the_same_page(db):
    create_orders(db, count=60, items_per_order=2)
    db.execute("INSERT INTO orders (id, customer_id, total_cents) VALUES (61, 1, 990)")

    pages = {name: version(db) for name, version in VERSIONS.items()}

    assert pages["join"] == pages["n_plus_one"] == pages["batched"]
    assert len(pages["join"]) == 50
    assert pages["join"][0] == {"id": 61, "customer": "ada", "total_cents": 990, "items": 0}
