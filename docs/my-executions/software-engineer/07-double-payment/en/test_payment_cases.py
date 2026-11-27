import threading

import pay_order_unsafe
import pytest
from pay_order import pay_order
from test_concurrent_payment import SlowFakeGateway


# Example: with the old version, the same concurrent scenario charges twice
def test_the_old_version_charges_twice(db_factory, pending_order_id):
    gateway = SlowFakeGateway()
    threads = [
        threading.Thread(target=pay_order_unsafe.pay_order, args=(db_factory(), gateway, pending_order_id))
        for _ in range(2)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert len(gateway.charges) == 2


# Example: a fake provider that declines the first card then accepts the next one
class DecliningOnceGateway(SlowFakeGateway):
    def __init__(self) -> None:
        super().__init__()
        self.declined = False

    def charge(self, card_token: str, amount_cents: int, idempotency_key: str | None = None) -> None:
        if not self.declined:
            self.declined = True
            raise self.DeclinedError("card declined")
        super().charge(card_token, amount_cents, idempotency_key)


# Good: a decline puts the order back to payment_failed, and the customer can retry
def test_a_declined_card_can_be_retried(db_factory, pending_order_id):
    conn, gateway = db_factory(), DecliningOnceGateway()

    with pytest.raises(RuntimeError):
        pay_order(conn, gateway, pending_order_id)
    status = conn.execute("SELECT status FROM orders WHERE id = %s", (pending_order_id,)).fetchone().status
    assert status == "payment_failed"

    pay_order(conn, gateway, pending_order_id)
    status = conn.execute("SELECT status FROM orders WHERE id = %s", (pending_order_id,)).fetchone().status
    assert status == "paid"
    assert gateway.charges == [f"order-{pending_order_id}"]
