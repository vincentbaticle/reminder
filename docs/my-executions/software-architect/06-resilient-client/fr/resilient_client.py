import random
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


# Bien : seules les erreurs passagères sont réessayées
class TransientError(Exception):
    """Timeout, connection reset, 503: the call may succeed if repeated."""


# Bien : le disjoncteur refuse sans appeler la dépendance
class CircuitOpenError(Exception):
    """The breaker refuses the call without contacting the dependency."""


# Bien : fermé, ouvert ou mi-ouvert selon les échecs et le temps
class CircuitBreaker:
    # Bien : seuil, délai de réouverture et horloge injectée
    def __init__(
        self,
        failure_threshold: int = 5,
        reset_timeout: float = 30.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._threshold = failure_threshold
        self._reset_timeout = reset_timeout
        self._clock = clock
        self._failures = 0
        self._opened_at: float | None = None

    # Bien : l'état se déduit de l'heure d'ouverture
    @property
    def state(self) -> str:
        if self._opened_at is None:
            return "closed"
        if self._clock() - self._opened_at >= self._reset_timeout:
            return "half_open"
        return "open"

    # Bien : refuser tant que le disjoncteur est ouvert
    def allow_request(self) -> bool:
        return self.state != "open"

    # Bien : un succès referme le disjoncteur
    def record_success(self) -> None:
        self._failures = 0
        self._opened_at = None

    # Bien : un échec en mi-ouvert rouvre, sinon il est compté
    def record_failure(self) -> None:
        if self.state == "half_open":
            self._opened_at = self._clock()
            return
        self._failures += 1
        if self._failures >= self._threshold:
            self._opened_at = self._clock()


# Bien : des retries plafonnés à une part du trafic
class RetryBudget:
    """Each request earns `ratio` token, each retry spends one."""

    # Bien : le budget part plein
    def __init__(self, ratio: float = 0.1, max_tokens: float = 10.0) -> None:
        self._ratio = ratio
        self._max = max_tokens
        self._tokens = max_tokens

    # Bien : chaque requête rapporte une fraction de jeton
    def record_request(self) -> None:
        self._tokens = min(self._max, self._tokens + self._ratio)

    # Bien : un retry coûte un jeton, plus de jeton, plus de retry
    def try_spend(self) -> bool:
        if self._tokens < 1:
            return False
        self._tokens -= 1
        return True


# Bien : jitter complet sous un plafond exponentiel
def backoff_delay(attempt: int, base: float, cap: float, rng: random.Random) -> float:
    """Full jitter: a random delay between 0 and the exponential ceiling."""
    return rng.uniform(0, min(cap, base * 2**attempt))


# Bien : délai d'attente, retries bornés, budget et disjoncteur réunis
class ResilientClient:
    # Bien : sleep et hasard injectés pour des tests sans attente
    def __init__(
        self,
        breaker: CircuitBreaker,
        budget: RetryBudget,
        timeout: float = 0.5,
        max_attempts: int = 3,
        base_delay: float = 0.1,
        max_delay: float = 2.0,
        sleep: Callable[[float], None] = time.sleep,
        rng: random.Random | None = None,
    ) -> None:
        self._breaker = breaker
        self._budget = budget
        self._timeout = timeout
        self._max_attempts = max_attempts
        self._base = base_delay
        self._cap = max_delay
        self._sleep = sleep
        self._rng = rng or random.Random()

    # Bien : un seul essai si l'appel n'est pas idempotent
    def call(self, operation: Callable[[float], T], *, idempotent: bool) -> T:
        self._budget.record_request()
        attempts = self._max_attempts if idempotent else 1
        for attempt in range(attempts):
            if not self._breaker.allow_request():
                raise CircuitOpenError("dependency marked as down")
            try:
                result = operation(self._timeout)
            except TransientError:
                self._breaker.record_failure()
                is_last = attempt == attempts - 1
                if is_last or not self._budget.try_spend():
                    raise
                self._sleep(backoff_delay(attempt, self._base, self._cap, self._rng))
                continue
            self._breaker.record_success()
            return result
        raise AssertionError("unreachable")
