import time


class TokenBucket:
    """Allow bursts of up to `capacity` requests, refilling at `rate` per second."""

    def __init__(self, rate, capacity, clock=time.monotonic):
        if not rate > 0 or not capacity > 0:
            raise ValueError("rate and capacity must be greater than zero")
        self.rate = rate
        self.capacity = capacity
        self._clock = clock
        self._tokens = float(capacity)
        self._last = clock()

    def _refill(self):
        now = self._clock()
        elapsed = max(0.0, now - self._last)
        self._last = now
        self._tokens = min(float(self.capacity), self._tokens + elapsed * self.rate)

    def allow(self, tokens=1):
        if not tokens > 0 or tokens > self.capacity:
            raise ValueError(f"tokens must be in (0, {self.capacity}], got {tokens!r}")
        self._refill()
        if self._tokens + 1e-9 >= tokens:
            self._tokens = max(0.0, self._tokens - tokens)
            return True
        return False

    @property
    def available(self):
        self._refill()
        return self._tokens
