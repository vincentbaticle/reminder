import pytest
from fakes import FakePayment, FakeShipping, FakeStock, FakeStore
from saga import InvalidTransition, OrderSaga, Saga, SagaState


# Bien : arrêt entre le débit et la sauvegarde de paid, la reprise ne redébite pas le client
def test_crash_after_charge_does_not_charge_twice():
    journal: list[str] = []
    payment = FakePayment("payment", journal)
    store = FakeStore(crash_on=SagaState.PAID)
    saga_runner = OrderSaga(FakeStock("stock", journal), payment, FakeShipping("shipping", journal), store)

    with pytest.raises(ConnectionError):
        saga_runner.run(Saga("o-5", 4990))
    resumed = store.load("o-5")
    assert resumed.state == SagaState.STOCK_RESERVED
    assert resumed.done == ["reserve_stock"]

    saga_runner.run(resumed)
    assert payment.calls == 2
    assert journal == ["stock.reserve", "payment.charge", "shipping.create"]
    assert store.load("o-5").state == SagaState.COMPLETED
    assert store.outbox == ["OrderConfirmed"]


# Bien : une transition non prévue est refusée au lieu de corrompre la commande
def test_forbidden_transition_raises():
    saga = Saga("o-6", 4990)
    with pytest.raises(InvalidTransition):
        saga.move_to(SagaState.COMPLETED)
    assert saga.state == SagaState.STARTED
