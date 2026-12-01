"""Per-key rate limiters behind one interface.

Three algorithms are provided: token bucket, fixed window counter and
sliding window log. Each takes an injectable ``Clock`` (a callable returning
seconds as a float, ``time.monotonic`` by default) so behaviour is fully
deterministic under test, and each guards its state with a lock.
"""

from __future__ import annotations

import threading
import time
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass
from typing import Callable

Clock = Callable[[], float]


class RateLimiter(ABC):
    """Common interface: decide whether one request for ``key`` may proceed."""

    def __init__(self, clock: Clock | None = None) -> None:
        self._clock: Clock = clock or time.monotonic
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        """Return ``True`` and consume quota if the request is within limits.

        Template method: reads the clock and runs the algorithm-specific
        check under the lock so the read-modify-write is atomic.
        """
        with self._lock:
            return self._allow(key, self._clock())

    @abstractmethod
    def _allow(self, key: str, now: float) -> bool:
        """Algorithm-specific decision; called with the lock held."""


def _require_positive(name: str, value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number")
    if value <= 0:
        raise ValueError(f"{name} must be positive")


def _require_positive_int(name: str, value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an int")
    if value <= 0:
        raise ValueError(f"{name} must be positive")


@dataclass
class _Bucket:
    tokens: float
    updated_at: float


class TokenBucketLimiter(RateLimiter):
    """Token bucket: ``capacity`` burst, refilled at ``refill_rate`` tokens/s.

    Buckets start full. Tokens are refilled lazily from the elapsed time on
    each call, so no background thread is needed.
    """

    def __init__(
        self, capacity: int, refill_rate: float, clock: Clock | None = None
    ) -> None:
        super().__init__(clock)
        _require_positive_int("capacity", capacity)
        _require_positive("refill_rate", refill_rate)
        self._capacity = capacity
        self._refill_rate = refill_rate
        self._buckets: dict[str, _Bucket] = {}

    def _allow(self, key: str, now: float) -> bool:
        bucket = self._buckets.get(key)
        if bucket is None:
            bucket = self._buckets[key] = _Bucket(float(self._capacity), now)
        elapsed = max(0.0, now - bucket.updated_at)
        bucket.tokens = min(
            float(self._capacity), bucket.tokens + elapsed * self._refill_rate
        )
        bucket.updated_at = now
        if bucket.tokens >= 1.0:
            bucket.tokens -= 1.0
            return True
        return False

    def available_tokens(self, key: str) -> float:
        """Tokens currently available to ``key`` (a read-only estimate)."""
        with self._lock:
            bucket = self._buckets.get(key)
            if bucket is None:
                return float(self._capacity)
            elapsed = max(0.0, self._clock() - bucket.updated_at)
            return min(
                float(self._capacity), bucket.tokens + elapsed * self._refill_rate
            )


class FixedWindowLimiter(RateLimiter):
    """Fixed window counter: at most ``limit`` requests per aligned window.

    Windows are aligned to multiples of ``window_seconds`` on the clock, so
    a client can send up to ``2 * limit`` requests across a window boundary.
    """

    def __init__(
        self, limit: int, window_seconds: float, clock: Clock | None = None
    ) -> None:
        super().__init__(clock)
        _require_positive_int("limit", limit)
        _require_positive("window_seconds", window_seconds)
        self._limit = limit
        self._window = window_seconds
        # key -> (window index, requests counted in that window)
        self._counters: dict[str, tuple[int, int]] = {}

    def _allow(self, key: str, now: float) -> bool:
        window_index = int(now // self._window)
        stored_index, count = self._counters.get(key, (window_index, 0))
        if stored_index != window_index:
            count = 0
        if count >= self._limit:
            self._counters[key] = (window_index, count)
            return False
        self._counters[key] = (window_index, count + 1)
        return True


class SlidingWindowLogLimiter(RateLimiter):
    """Sliding window log: at most ``limit`` requests in any trailing window.

    Stores the timestamp of every accepted request, which makes it exact but
    costs O(limit) memory per key. Rejected requests are not logged, so a
    client hammering the limiter does not extend its own lock-out.
    """

    def __init__(
        self, limit: int, window_seconds: float, clock: Clock | None = None
    ) -> None:
        super().__init__(clock)
        _require_positive_int("limit", limit)
        _require_positive("window_seconds", window_seconds)
        self._limit = limit
        self._window = window_seconds
        self._logs: dict[str, deque[float]] = {}

    def _allow(self, key: str, now: float) -> bool:
        log = self._logs.setdefault(key, deque())
        cutoff = now - self._window
        # The window is the half-open interval (now - window, now].
        while log and log[0] <= cutoff:
            log.popleft()
        if len(log) >= self._limit:
            return False
        log.append(now)
        return True
