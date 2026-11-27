import sqlite3
from typing import Protocol

# Ce qui change : les nombres magiques deviennent des constantes nommées
VAT_RATE = 0.20
LOYALTY_MIN_ORDERS = 10
DISCOUNT_FACTOR = 0.9


# Ce qui change : une erreur métier nommée, qui hérite toujours d'Exception
class OutOfStockError(Exception):
    pass


# Ce qui change : un seul contrat pour toutes les remises
class Discount(Protocol):
    def apply(self, subtotal: float, order: dict) -> float: ...


# Bien : l'absence de remise est une remise comme les autres
class NoDiscount:
    def apply(self, subtotal: float, order: dict) -> float:
        return subtotal


# Bien : la remise fidélité respecte le contrat
class LoyaltyDiscount:
    def apply(self, subtotal: float, order: dict) -> float:
        if order["customer"]["orders_count"] > LOYALTY_MIN_ORDERS:
            return subtotal * DISCOUNT_FACTOR
        return subtotal


# Ce qui change : le code du coupon passe au constructeur, la signature est la même pour tous
class CouponDiscount:
    def __init__(self, code: str) -> None:
        self._code = code

    def apply(self, subtotal: float, order: dict) -> float:
        if self._code == "ETE10":
            return subtotal * DISCOUNT_FACTOR
        return subtotal


# Ce qui change : le calcul TTC n'est écrit qu'une fois, en fonction pure
def price_with_vat(order: dict, discount: Discount) -> float:
    subtotal = sum(item["price"] * item["qty"] for item in order["items"])
    return round(discount.apply(subtotal, order) * (1 + VAT_RATE), 2)


# Ce qui change : le port de stockage, décrit avec les mots du métier
class OrderStore(Protocol):
    def stock_of(self, product_id: int) -> int: ...
    def save(self, customer_id: int, total: float) -> None: ...


# Ce qui change : le port de notification n'expose que ce dont le métier a besoin
class Notifier(Protocol):
    def order_confirmed(self, email: str, total: float) -> None: ...


# Ce qui change : une orchestration courte, qui reçoit ses dépendances
class PlaceOrder:
    def __init__(self, store: OrderStore, notifier: Notifier) -> None:
        self._store = store
        self._notifier = notifier

    # Bien : vérifier le stock, calculer, enregistrer, notifier, dans cet ordre
    def execute(self, order: dict, discount: Discount) -> float:
        for item in order["items"]:
            if self._store.stock_of(item["id"]) < item["qty"]:
                raise OutOfStockError(item["id"])
        total = price_with_vat(order, discount)
        self._store.save(order["customer"]["id"], total)
        self._notifier.order_confirmed(order["customer"]["email"], total)
        return total


# Bien : l'adaptateur SQLite reçoit sa connexion au lieu de la créer
class SqliteOrderStore:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    # Bien : une requête paramétrée par appel
    def stock_of(self, product_id: int) -> int:
        row = self._connection.execute(
            "SELECT stock FROM products WHERE id = ?", (product_id,)
        ).fetchone()
        return row[0]

    # Bien : l'écriture et sa validation restent dans l'adaptateur
    def save(self, customer_id: int, total: float) -> None:
        self._connection.execute(
            "INSERT INTO orders (customer_id, total) VALUES (?, ?)", (customer_id, total)
        )
        self._connection.commit()
