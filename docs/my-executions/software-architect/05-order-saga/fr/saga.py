from collections.abc import Callable
from dataclasses import dataclass, field
from enum import StrEnum


# Bien : les états de la saga, nommés
class SagaState(StrEnum):
    STARTED = "started"
    STOCK_RESERVED = "stock_reserved"
    PAID = "paid"
    COMPLETED = "completed"
    COMPENSATING = "compensating"
    CANCELLED = "cancelled"


# Bien : les transitions permises, tout le reste est refusé
ALLOWED = {
    SagaState.STARTED: {SagaState.STOCK_RESERVED, SagaState.COMPENSATING},
    SagaState.STOCK_RESERVED: {SagaState.PAID, SagaState.COMPENSATING},
    SagaState.PAID: {SagaState.COMPLETED, SagaState.COMPENSATING},
    SagaState.COMPENSATING: {SagaState.CANCELLED},
}


# Bien : un refus métier définitif, distinct d'un délai dépassé
class StepRejected(Exception):
    """Definitive business refusal: no retry, compensate."""


# Bien : une transition interdite lève une erreur
class InvalidTransition(Exception):
    pass


# Bien : l'état persistant d'une commande et les étapes déjà faites
@dataclass
class Saga:
    order_id: str
    amount_cents: int
    state: SagaState = SagaState.STARTED
    done: list[str] = field(default_factory=list)

    # Bien : refuser une transition non prévue
    def move_to(self, new_state: SagaState) -> None:
        if new_state not in ALLOWED.get(self.state, set()):
            raise InvalidTransition(f"{self.state} -> {new_state}")
        self.state = new_state


# Bien : une étape, sa compensation et l'état atteint
@dataclass(frozen=True)
class Step:
    name: str
    action: Callable[[Saga, str], None]
    compensation: Callable[[Saga, str], None] | None
    reached: SagaState


# Bien : l'orchestrateur, l'étape la plus dure à annuler en dernier
class OrderSaga:
    def __init__(self, stock, payment, shipping, store) -> None:
        self._store = store
        self._steps = [
            Step("reserve_stock",
                 lambda s, k: stock.reserve(s.order_id, key=k),
                 lambda s, k: stock.release(s.order_id, key=k),
                 SagaState.STOCK_RESERVED),
            Step("charge_payment",
                 lambda s, k: payment.charge(s.order_id, s.amount_cents, key=k),
                 lambda s, k: payment.refund(s.order_id, key=k),
                 SagaState.PAID),
            Step("create_shipment",
                 lambda s, k: shipping.create(s.order_id, key=k),
                 None,
                 SagaState.COMPLETED),
        ]

    # Bien : reprendre où la saga s'est arrêtée, compenser sur un refus
    def run(self, saga: Saga) -> Saga:
        if saga.state == SagaState.COMPENSATING:
            return self._compensate(saga)
        for step in self._steps:
            if step.name in saga.done:
                continue
            try:
                step.action(saga, f"{saga.order_id}:{step.name}")
            except StepRejected:
                saga.move_to(SagaState.COMPENSATING)
                self._store.save(saga)
                return self._compensate(saga)
            saga.done.append(step.name)
            saga.move_to(step.reached)
            event = "OrderConfirmed" if step.reached == SagaState.COMPLETED else None
            self._store.save(saga, event=event)
        return saga

    # Bien : compenser dans l'ordre inverse, puis publier OrderCancelled
    def _compensate(self, saga: Saga) -> Saga:
        by_name = {step.name: step for step in self._steps}
        for name in reversed(saga.done):
            step = by_name[name]
            if step.compensation is not None:
                step.compensation(saga, f"{saga.order_id}:{name}:undo")
        saga.move_to(SagaState.CANCELLED)
        self._store.save(saga, event="OrderCancelled")
        return saga
