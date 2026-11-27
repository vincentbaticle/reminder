import random

from resilient_client import CircuitBreaker, ResilientClient, RetryBudget, TransientError


# Exemple : une dépendance qui échoue `failures` fois, puis répond "ok"
class FlakyDependency:
    def __init__(self, failures: int) -> None:
        self._failures = failures
        self.calls = 0

    def __call__(self, timeout: float) -> str:
        self.calls += 1
        if self.calls <= self._failures:
            raise TransientError(f"timeout after {timeout} s")
        return "ok"


# Exemple : un client avec sleep enregistré, horloge modifiable et hasard à graine fixe
def make_client(
    sleeps: list[float],
    now: list[float],
    threshold: int = 5,
    budget: RetryBudget | None = None,
) -> tuple[ResilientClient, CircuitBreaker]:
    breaker = CircuitBreaker(failure_threshold=threshold, reset_timeout=30.0, clock=lambda: now[0])
    client = ResilientClient(
        breaker,
        budget or RetryBudget(),
        sleep=sleeps.append,
        rng=random.Random(42),
    )
    return client, breaker
