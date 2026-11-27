import copy

from saga import OrderSaga, Saga, SagaState, StepRejected


# Example: a fake participant that logs each effect and ignores a key already seen
class FakeParticipant:
    def __init__(self, name: str, journal: list[str], rejected: tuple[str, ...] = ()) -> None:
        self._name = name
        self._journal = journal
        self._rejected = rejected
        self.seen_keys: set[str] = set()
        self.calls = 0

    def _handle(self, operation: str, key: str) -> None:
        self.calls += 1
        if operation in self._rejected:
            raise StepRejected(f"{self._name}.{operation} refused")
        if key in self.seen_keys:
            return
        self.seen_keys.add(key)
        self._journal.append(f"{self._name}.{operation}")


# Example: the fake stock service
class FakeStock(FakeParticipant):
    def reserve(self, order_id: str, key: str) -> None:
        self._handle("reserve", key)

    def release(self, order_id: str, key: str) -> None:
        self._handle("release", key)


# Example: the fake payment service
class FakePayment(FakeParticipant):
    def charge(self, order_id: str, amount_cents: int, key: str) -> None:
        self._handle("charge", key)

    def refund(self, order_id: str, key: str) -> None:
        self._handle("refund", key)


# Example: the fake shipping service
class FakeShipping(FakeParticipant):
    def create(self, order_id: str, key: str) -> None:
        self._handle("create", key)


# Example: a fake store that keeps the last saved copy and the outbox
class FakeStore:
    def __init__(self, crash_on: SagaState | None = None) -> None:
        self._saved: dict[str, Saga] = {}
        self._crash_on = crash_on
        self.outbox: list[str] = []

    def save(self, saga: Saga, event: str | None = None) -> None:
        if saga.state == self._crash_on:
            self._crash_on = None
            raise ConnectionError("orchestrator stopped before saving")
        self._saved[saga.order_id] = copy.deepcopy(saga)
        if event is not None:
            self.outbox.append(event)

    def load(self, order_id: str) -> Saga:
        return copy.deepcopy(self._saved[order_id])


# Example: the orchestrator wired with the fakes, and the shared journal
def build(reject_payment: bool = False, reject_shipping: bool = False, store: FakeStore | None = None):
    journal: list[str] = []
    store = store or FakeStore()
    saga_runner = OrderSaga(
        stock=FakeStock("stock", journal),
        payment=FakePayment("payment", journal, ("charge",) if reject_payment else ()),
        shipping=FakeShipping("shipping", journal, ("create",) if reject_shipping else ()),
        store=store,
    )
    return saga_runner, journal, store
