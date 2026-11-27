import threading
import time

from pay_order import PaymentInProgress, pay_order


# Good: a slow fake provider, which widens the concurrency window and records the charges
class SlowFakeGateway:
    DeclinedError = RuntimeError

    def __init__(self) -> None:
        self.charges: list[str | None] = []
        self._lock = threading.Lock()

    # Good: a 50 ms wait, then the charge is recorded under a lock
    def charge(self, card_token: str, amount_cents: int, idempotency_key: str | None = None) -> None:
        time.sleep(0.05)
        with self._lock:
            self.charges.append(idempotency_key)


# Good: two simultaneous payments on a real database, a single charge expected
def test_two_simultaneous_payments_charge_once(db_factory, pending_order_id):
    gateway = SlowFakeGateway()
    errors: list[Exception] = []

    # Example: each thread opens its own connection
    def attempt():
        try:
            pay_order(db_factory(), gateway, pending_order_id)
        except PaymentInProgress as exc:
            errors.append(exc)

    threads = [threading.Thread(target=attempt) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert gateway.charges == [f"order-{pending_order_id}"]
    assert len(errors) == 1
