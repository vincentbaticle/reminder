import pytest
from fakes import FlakyDependency, make_client
from resilient_client import CircuitOpenError, RetryBudget, TransientError


# Bien : un appel idempotent est réessayé avec des délais croissants et bornés
def test_idempotent_call_is_retried_with_growing_bounded_delays():
    sleeps, now = [], [0.0]
    client, _ = make_client(sleeps, now)
    dependency = FlakyDependency(failures=2)

    assert client.call(dependency, idempotent=True) == "ok"
    assert dependency.calls == 3
    assert 0 <= sleeps[0] <= 0.1
    assert 0 <= sleeps[1] <= 0.2


# Bien : un appel non idempotent n'est jamais réessayé
def test_non_idempotent_call_is_never_retried():
    sleeps, now = [], [0.0]
    client, _ = make_client(sleeps, now)
    dependency = FlakyDependency(failures=1)

    with pytest.raises(TransientError):
        client.call(dependency, idempotent=False)
    assert dependency.calls == 1


# Bien : le disjoncteur s'ouvre, puis laisse passer un essai
def test_breaker_opens_then_lets_a_trial_through():
    sleeps, now = [], [0.0]
    client, breaker = make_client(sleeps, now, threshold=2)
    always_down = FlakyDependency(failures=100)
    for _ in range(2):
        with pytest.raises(TransientError):
            client.call(always_down, idempotent=False)

    with pytest.raises(CircuitOpenError):
        client.call(always_down, idempotent=False)
    assert always_down.calls == 2

    now[0] = 31.0
    assert client.call(FlakyDependency(failures=0), idempotent=True) == "ok"
    assert breaker.state == "closed"


# Bien : un budget vide arrête les retries
def test_empty_budget_stops_retries():
    sleeps, now = [], [0.0]
    client, _ = make_client(sleeps, now, budget=RetryBudget(ratio=0.1, max_tokens=0))
    dependency = FlakyDependency(failures=1)

    with pytest.raises(TransientError):
        client.call(dependency, idempotent=True)
    assert dependency.calls == 1
