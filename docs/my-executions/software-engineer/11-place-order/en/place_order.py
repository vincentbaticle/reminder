import sqlite3
from typing import Protocol

# What changes: the magic numbers become named constants
VAT_RATE = 0.20
LOYALTY_MIN_ORDERS = 10
DISCOUNT_FACTOR = 0.9


# What changes: a named business error, which still inherits from Exception
class OutOfStockError(Exception):
    pass


# What changes: a single contract for every discount
class Discount(Protocol):
    def apply(self, subtotal: float, order: dict) -> float: ...


# Good: no discount is a discount like any other
class NoDiscount:
    def apply(self, subtotal: float, order: dict) -> float:
        return subtotal


# Good: the loyalty discount honors the contract
class LoyaltyDiscount:
    def apply(self, subtotal: float, order: dict) -> float:
        if order["customer"]["orders_count"] > LOYALTY_MIN_ORDERS:
            return subtotal * DISCOUNT_FACTOR
        return subtotal


# What changes: the coupon code moves to the constructor, the signature is the same for all
class CouponDiscount:
    def __init__(self, code: str) -> None:
        self._code = code

    def apply(self, subtotal: float, order: dict) -> float:
        if self._code == "ETE10":
            return subtotal * DISCOUNT_FACTOR
        return subtotal


# What changes: the VAT-inclusive calculation is written once, as a pure function
def price_with_vat(order: dict, discount: Discount) -> float:
    subtotal = sum(item["price"] * item["qty"] for item in order["items"])
    return round(discount.apply(subtotal, order) * (1 + VAT_RATE), 2)


# What changes: the storage port, described in business words
class OrderStore(Protocol):
    def stock_of(self, product_id: int) -> int: ...
    def save(self, customer_id: int, total: float) -> None: ...


# What changes: the notification port only exposes what the business needs
class Notifier(Protocol):
    def order_confirmed(self, email: str, total: float) -> None: ...


# What changes: a short orchestration that receives its dependencies
class PlaceOrder:
    def __init__(self, store: OrderStore, notifier: Notifier) -> None:
        self._store = store
        self._notifier = notifier

    # Good: check stock, compute, save, notify, in that order
    def execute(self, order: dict, discount: Discount) -> float:
        for item in order["items"]:
            if self._store.stock_of(item["id"]) < item["qty"]:
                raise OutOfStockError(item["id"])
        total = price_with_vat(order, discount)
        self._store.save(order["customer"]["id"], total)
        self._notifier.order_confirmed(order["customer"]["email"], total)
        return total


# Good: the SQLite adapter receives its connection instead of creating it
class SqliteOrderStore:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    # Good: one parameterized query per call
    def stock_of(self, product_id: int) -> int:
        row = self._connection.execute(
            "SELECT stock FROM products WHERE id = ?", (product_id,)
        ).fetchone()
        return row[0]

    # Good: the write and its commit stay in the adapter
    def save(self, customer_id: int, total: float) -> None:
        self._connection.execute(
            "INSERT INTO orders (customer_id, total) VALUES (?, ?)", (customer_id, total)
        )
        self._connection.commit()
