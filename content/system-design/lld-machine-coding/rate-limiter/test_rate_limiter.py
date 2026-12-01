"""Deterministic tests for the rate limiters using a fake clock."""

import sys
import threading
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

from rate_limiter import (  # noqa: E402
    FixedWindowLimiter,
    RateLimiter,
    SlidingWindowLogLimiter,
    TokenBucketLimiter,
)


class FakeClock:
    """Manually advanced clock measured in seconds."""

    def __init__(self, start: float = 0.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


def burst(limiter: RateLimiter, key: str, attempts: int) -> int:
    """Number of allowed requests out of ``attempts`` at the current instant."""
    return sum(limiter.allow(key) for _ in range(attempts))


def make_limiters(clock: FakeClock) -> list[RateLimiter]:
    return [
        TokenBucketLimiter(capacity=3, refill_rate=1.0, clock=clock),
        FixedWindowLimiter(limit=3, window_seconds=10, clock=clock),
        SlidingWindowLogLimiter(limit=3, window_seconds=10, clock=clock),
    ]


# ------------------------------------------------------------ shared contract
@pytest.mark.parametrize("index", [0, 1, 2])
def test_every_algorithm_enforces_the_limit(clock: FakeClock, index: int) -> None:
    limiter = make_limiters(clock)[index]
    assert isinstance(limiter, RateLimiter)
    assert burst(limiter, "user", 10) == 3
    assert limiter.allow("user") is False


@pytest.mark.parametrize("index", [0, 1, 2])
def test_limits_are_tracked_per_key(clock: FakeClock, index: int) -> None:
    limiter = make_limiters(clock)[index]
    assert burst(limiter, "alice", 5) == 3
    assert burst(limiter, "bob", 5) == 3
    assert limiter.allow("alice") is False


@pytest.mark.parametrize("index", [0, 1, 2])
def test_quota_recovers_after_enough_time(clock: FakeClock, index: int) -> None:
    limiter = make_limiters(clock)[index]
    assert burst(limiter, "user", 5) == 3
    clock.advance(10)
    assert burst(limiter, "user", 5) == 3


@pytest.mark.parametrize("index", [0, 1, 2])
def test_thread_safety_never_exceeds_limit(index: int) -> None:
    clock = FakeClock()
    limiter = [
        TokenBucketLimiter(capacity=100, refill_rate=1.0, clock=clock),
        FixedWindowLimiter(limit=100, window_seconds=60, clock=clock),
        SlidingWindowLogLimiter(limit=100, window_seconds=60, clock=clock),
    ][index]
    allowed: list[int] = []
    start = threading.Barrier(8)

    def worker() -> None:
        start.wait()
        allowed.append(burst(limiter, "shared", 200))

    pool = [threading.Thread(target=worker) for _ in range(8)]
    for thread in pool:
        thread.start()
    for thread in pool:
        thread.join()
    assert sum(allowed) == 100


# --------------------------------------------------------------- token bucket
def test_token_bucket_refills_gradually(clock: FakeClock) -> None:
    limiter = TokenBucketLimiter(capacity=4, refill_rate=2.0, clock=clock)
    assert burst(limiter, "k", 10) == 4
    clock.advance(0.25)
    assert limiter.allow("k") is False  # only half a token so far
    clock.advance(0.25)
    assert limiter.allow("k") is True
    assert limiter.allow("k") is False
    clock.advance(1.0)
    assert burst(limiter, "k", 10) == 2


def test_token_bucket_never_exceeds_capacity(clock: FakeClock) -> None:
    limiter = TokenBucketLimiter(capacity=5, refill_rate=10.0, clock=clock)
    assert burst(limiter, "k", 2) == 2
    clock.advance(3600)
    assert limiter.available_tokens("k") == 5.0
    assert burst(limiter, "k", 50) == 5
    assert limiter.available_tokens("never-seen") == 5.0


def test_token_bucket_ignores_clock_going_backwards(clock: FakeClock) -> None:
    limiter = TokenBucketLimiter(capacity=1, refill_rate=1.0, clock=clock)
    assert limiter.allow("k") is True
    clock.advance(-5)
    assert limiter.allow("k") is False
    clock.advance(1)
    assert limiter.allow("k") is True


# --------------------------------------------------------------- fixed window
def test_fixed_window_resets_on_aligned_boundary(clock: FakeClock) -> None:
    limiter = FixedWindowLimiter(limit=2, window_seconds=10, clock=clock)
    clock.advance(7)
    assert burst(limiter, "k", 5) == 2
    clock.advance(2.5)  # t = 9.5, still window [0, 10)
    assert limiter.allow("k") is False
    clock.advance(0.5)  # t = 10, new window
    assert burst(limiter, "k", 5) == 2


def test_fixed_window_allows_double_burst_across_boundary(clock: FakeClock) -> None:
    limiter = FixedWindowLimiter(limit=5, window_seconds=10, clock=clock)
    clock.advance(9.5)
    first = burst(limiter, "k", 5)
    clock.advance(1.0)  # t = 10.5
    second = burst(limiter, "k", 5)
    # Ten requests inside one second: the well-known boundary weakness.
    assert (first, second) == (5, 5)


# ---------------------------------------------------------------- sliding log
def test_sliding_log_blocks_the_boundary_burst(clock: FakeClock) -> None:
    limiter = SlidingWindowLogLimiter(limit=5, window_seconds=10, clock=clock)
    clock.advance(9.5)
    assert burst(limiter, "k", 5) == 5
    clock.advance(1.0)  # t = 10.5; the five requests at 9.5 are still in window
    assert burst(limiter, "k", 5) == 0
    clock.advance(9.0)  # t = 19.5; exactly one window later they expire
    assert burst(limiter, "k", 5) == 5


def test_sliding_log_expires_requests_individually(clock: FakeClock) -> None:
    limiter = SlidingWindowLogLimiter(limit=2, window_seconds=10, clock=clock)
    assert limiter.allow("k") is True  # t = 0
    clock.advance(4)
    assert limiter.allow("k") is True  # t = 4
    clock.advance(4)
    assert limiter.allow("k") is False  # t = 8, both still inside
    clock.advance(2)
    assert limiter.allow("k") is True  # t = 10, request at t = 0 expired
    assert limiter.allow("k") is False
    clock.advance(4)
    assert limiter.allow("k") is True  # t = 14, request at t = 4 expired


def test_sliding_log_does_not_record_rejected_requests(clock: FakeClock) -> None:
    limiter = SlidingWindowLogLimiter(limit=1, window_seconds=10, clock=clock)
    assert limiter.allow("k") is True
    for _ in range(9):
        clock.advance(1)
        assert limiter.allow("k") is False
    clock.advance(1)  # t = 10: rejections did not extend the lock-out
    assert limiter.allow("k") is True


# ----------------------------------------------------------------- validation
@pytest.mark.parametrize(
    "factory",
    [
        lambda: TokenBucketLimiter(capacity=0, refill_rate=1.0),
        lambda: TokenBucketLimiter(capacity=5, refill_rate=0),
        lambda: TokenBucketLimiter(capacity=5, refill_rate=-1.0),
        lambda: FixedWindowLimiter(limit=0, window_seconds=1),
        lambda: FixedWindowLimiter(limit=1, window_seconds=0),
        lambda: SlidingWindowLogLimiter(limit=-1, window_seconds=1),
        lambda: SlidingWindowLogLimiter(limit=1, window_seconds=-1),
    ],
)
def test_invalid_configuration_raises_value_error(factory) -> None:
    with pytest.raises(ValueError):
        factory()


def test_non_integer_limit_raises_type_error() -> None:
    with pytest.raises(TypeError):
        TokenBucketLimiter(capacity=2.5, refill_rate=1.0)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        FixedWindowLimiter(limit="3", window_seconds=1)  # type: ignore[arg-type]


def test_default_clock_is_usable_without_injection() -> None:
    limiter = FixedWindowLimiter(limit=1, window_seconds=3600)
    assert limiter.allow("k") in (True, False)
