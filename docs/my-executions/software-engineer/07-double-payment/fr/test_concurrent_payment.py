import threading
import time

from pay_order import PaymentInProgress, pay_order


# Bien : un faux prestataire lent, qui élargit la fenêtre de concurrence et enregistre les débits
class SlowFakeGateway:
    DeclinedError = RuntimeError

    def __init__(self) -> None:
        self.charges: list[str | None] = []
        self._lock = threading.Lock()

    # Bien : 50 ms d'attente, puis le débit est noté sous verrou
    def charge(self, card_token: str, amount_cents: int, idempotency_key: str | None = None) -> None:
        time.sleep(0.05)
        with self._lock:
            self.charges.append(idempotency_key)


# Bien : deux paiements simultanés sur une vraie base, un seul débit attendu
def test_two_simultaneous_payments_charge_once(db_factory, pending_order_id):
    gateway = SlowFakeGateway()
    errors: list[Exception] = []

    # Exemple : chaque thread ouvre sa propre connexion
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
