import time


class TokenBucket:
    """Allow bursts of up to `capacity` requests, refilling at `rate` per second."""

    def __init__(self, rate, capacity, clock=time.monotonic):
        raise NotImplementedError

    def allow(self, tokens=1):
        raise NotImplementedError

    @property
    def available(self):
        raise NotImplementedError
