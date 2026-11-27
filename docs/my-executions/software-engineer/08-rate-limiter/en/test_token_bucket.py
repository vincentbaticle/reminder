import time
from collections.abc import Callable


# Good: the clock is injected, the bucket is tested without real waiting
class TokenBucket:
    def __init__(
        self,
        capacity: int,
        refill_per_second: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._capacity = capacity
        self._refill_per_second = refill_per_second
        self._clock = clock
        self._tokens = float(capacity)
        self._updated_at = clock()

    # Good: refill from the elapsed time, cap, then take a token if one is left
    def allow(self) -> bool:
        now = self._clock()
        elapsed = now - self._updated_at
        self._tokens = min(self._capacity, self._tokens + elapsed * self._refill_per_second)
        self._updated_at = now
        if self._tokens >= 1:
            self._tokens -= 1
            return True
        return False


# Good: the clock moves by hand, the test is deterministic
def test_bucket_refills_over_time():
    now = [0.0]
    bucket = TokenBucket(capacity=2, refill_per_second=1, clock=lambda: now[0])

    assert bucket.allow() is True
    assert bucket.allow() is True
    assert bucket.allow() is False

    now[0] = 1.0
    assert bucket.allow() is True
    assert bucket.allow() is False
