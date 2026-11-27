from fakes import build
from saga import Saga, SagaState


# Bien : un paiement refusé libère le stock et publie OrderCancelled
def test_declined_payment_releases_the_stock():
    saga_runner, journal, store = build(reject_payment=True)
    saga = saga_runner.run(Saga("o-2", 4990))
    assert saga.state == SagaState.CANCELLED
    assert journal == ["stock.reserve", "stock.release"]
    assert store.outbox == ["OrderCancelled"]


# Bien : les compensations passent dans l'ordre inverse
def test_shipping_failure_compensates_in_reverse_order():
    saga_runner, journal, _ = build(reject_shipping=True)
    saga_runner.run(Saga("o-3", 4990))
    assert journal[-2:] == ["payment.refund", "stock.release"]


# Bien : une reprise après arrêt ne refait pas les étapes finies
def test_resume_after_crash_does_not_redo_finished_steps():
    saga_runner, journal, _ = build()
    saga = Saga("o-4", 4990, state=SagaState.STOCK_RESERVED, done=["reserve_stock"])
    saga_runner.run(saga)
    assert journal == ["payment.charge", "shipping.create"]
