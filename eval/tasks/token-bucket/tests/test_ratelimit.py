import time

import pytest

from ratelimit import TokenBucket


class FakeClock:
    def __init__(self, start=1000.0):
        self.now = start

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


def make(rate=1, capacity=3):
    clock = FakeClock()
    return TokenBucket(rate, capacity, clock=clock), clock


def test_starts_full_and_drains():
    bucket, _ = make(capacity=3)
    assert bucket.available == pytest.approx(3)
    assert [bucket.allow() for _ in range(4)] == [True, True, True, False]


def test_refills_over_time():
    bucket, clock = make(rate=2, capacity=4)
    for _ in range(4):
        assert bucket.allow()
    assert not bucket.allow()
    clock.advance(0.5)
    assert bucket.allow()
    assert not bucket.allow()


def test_fractional_refill():
    bucket, clock = make(rate=2, capacity=4)
    bucket.allow(4)
    clock.advance(0.25)
    assert bucket.available == pytest.approx(0.5)
    assert not bucket.allow()
    clock.advance(0.25)
    assert bucket.allow()


def test_never_above_capacity():
    bucket, clock = make(rate=10, capacity=3)
    clock.advance(100)
    assert bucket.available == pytest.approx(3)
    bucket.allow(2)
    assert bucket.available == pytest.approx(1)


def test_failed_allow_consumes_nothing():
    bucket, clock = make(rate=1, capacity=5)
    bucket.allow(4)
    assert not bucket.allow(3)
    assert bucket.available == pytest.approx(1)
    clock.advance(2)
    assert bucket.allow(3)
    assert bucket.available == pytest.approx(0)


def test_multi_token_requests():
    bucket, _ = make(rate=1, capacity=10)
    assert bucket.allow(7)
    assert not bucket.allow(4)
    assert bucket.allow(3)


def test_available_is_read_only():
    bucket, _ = make()
    with pytest.raises(AttributeError):
        bucket.available = 100


@pytest.mark.parametrize("tokens", [0, -1, 4])
def test_bad_token_counts(tokens):
    bucket, _ = make(capacity=3)
    with pytest.raises(ValueError):
        bucket.allow(tokens)
    assert bucket.available == pytest.approx(3)


@pytest.mark.parametrize("rate, capacity", [(0, 5), (-1, 5), (1, 0), (1, -2)])
def test_bad_settings(rate, capacity):
    with pytest.raises(ValueError):
        TokenBucket(rate, capacity, clock=FakeClock())


def test_default_clock_is_monotonic():
    bucket = TokenBucket(1000, 2)
    assert bucket.allow(2)
    time.sleep(0.01)
    assert bucket.allow()
