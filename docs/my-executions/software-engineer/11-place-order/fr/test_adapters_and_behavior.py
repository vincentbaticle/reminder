import importlib
import sqlite3
import sys

import pytest
from place_order import (
    LoyaltyDiscount,
    NoDiscount,
    OutOfStockError,
    PlaceOrder,
    SqliteOrderStore,
    price_with_vat,
)
from test_place_order import FakeNotifier, FakeStore

ORDER = {
    "customer": {"id": 7, "email": "ada@example.com", "orders_count": 12},
    "items": [{"id": 1, "price": 19.99, "qty": 3}, {"id": 2, "price": 5.5, "qty": 1}],
}


# Exemple : le devis de l'ancien OrderManager.quote, recopié pour comparer
def legacy_quote(order):
    total = 0
    for item in order["items"]:
        total += item["price"] * item["qty"]
    return round(total * 1.2, 2)


# Bien : l'ancien quote(order) devient price_with_vat(order, NoDiscount()), à l'identique
def test_quote_is_unchanged():
    assert price_with_vat(ORDER, NoDiscount()) == legacy_quote(ORDER)


# Bien : la remise fidélité s'applique au-delà de 10 commandes, pas à 10
def test_loyalty_discount_starts_after_ten_orders():
    loyal = LoyaltyDiscount().apply(100.0, ORDER)
    ten_orders = LoyaltyDiscount().apply(100.0, {"customer": {"orders_count": 10}})

    assert (loyal, ten_orders) == (90.0, 100.0)


# Bien : un stock insuffisant lève OutOfStockError, rien n'est enregistré ni envoyé
def test_out_of_stock_saves_and_sends_nothing():
    store, notifier = FakeStore({1: 2, 2: 5}), FakeNotifier()

    with pytest.raises(OutOfStockError):
        PlaceOrder(store, notifier).execute(ORDER, NoDiscount())

    assert issubclass(OutOfStockError, Exception)
    assert store.saved == [] and notifier.sent == []


# Bien : l'adaptateur SQLite lit le stock et enregistre la commande sur une vraie base en mémoire
def test_sqlite_store_reads_stock_and_saves():
    connection = sqlite3.connect(":memory:")
    connection.execute("CREATE TABLE products (id INTEGER PRIMARY KEY, stock INTEGER)")
    connection.execute("CREATE TABLE orders (customer_id INTEGER, total REAL)")
    connection.execute("INSERT INTO products VALUES (1, 4)")
    store = SqliteOrderStore(connection)

    store.save(7, 108.0)

    assert store.stock_of(1) == 4
    assert connection.execute("SELECT customer_id, total FROM orders").fetchall() == [(7, 108.0)]


# Bien : l'assemblage du démarrage se construit sans contacter le serveur SMTP
def test_composition_builds_without_sending(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    sys.modules.pop("composition", None)

    composition = importlib.import_module("composition")

    assert isinstance(composition.place_order, PlaceOrder)
    assert (tmp_path / "shop.db").exists()
