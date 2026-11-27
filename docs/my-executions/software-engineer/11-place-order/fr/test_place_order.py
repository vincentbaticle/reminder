from place_order import CouponDiscount, PlaceOrder


# Bien : un faux stockage qui garde le stock en mémoire et note les enregistrements
class FakeStore:
    def __init__(self, stock: dict[int, int]) -> None:
        self.stock = stock
        self.saved: list[tuple[int, float]] = []

    def stock_of(self, product_id: int) -> int:
        return self.stock[product_id]

    def save(self, customer_id: int, total: float) -> None:
        self.saved.append((customer_id, total))


# Bien : un faux notifieur qui note les e-mails au lieu de les envoyer
class FakeNotifier:
    def __init__(self) -> None:
        self.sent: list[tuple[str, float]] = []

    def order_confirmed(self, email: str, total: float) -> None:
        self.sent.append((email, total))


# Bien : le coupon puis la TVA, vérifiés sans base ni serveur SMTP
def test_coupon_is_applied_then_vat() -> None:
    store, notifier = FakeStore({1: 5}), FakeNotifier()
    order = {"customer": {"id": 7, "email": "ada@example.com", "orders_count": 0},
             "items": [{"id": 1, "price": 50.0, "qty": 2}]}

    total = PlaceOrder(store, notifier).execute(order, CouponDiscount("ETE10"))

    assert total == 108.0
    assert store.saved == [(7, 108.0)]
    assert notifier.sent == [("ada@example.com", 108.0)]
