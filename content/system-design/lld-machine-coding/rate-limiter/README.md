# Rate Limiter

Level: intermediate. Patterns: Strategy (interchangeable algorithms), Template Method (`allow` wraps `_allow`), dependency injection (clock).

Code: [rate_limiter.py](rate_limiter.py) | Tests: [test_rate_limiter.py](test_rate_limiter.py) | Back to the [LLD index](../README.md)

## Requirements

### Functional

- One interface: `allow(key) -> bool`. `True` means the request may proceed and quota was consumed.
- Limits are tracked independently per key (user id, API key, IP address).
- Three interchangeable algorithms: token bucket, fixed window counter, sliding window log.
- The clock is injected so tests are deterministic; the default is `time.monotonic`.
- Safe to call from multiple threads.
- Invalid configuration (zero or negative limits, rates or windows) is rejected at construction.

### Out of scope

- Distributed limiting across processes or machines (discussed under follow-ups).
- Different limits per key or per endpoint tier, and weighted requests.
- Eviction of state for keys that have gone quiet.
- Queuing or delaying requests; this limiter only accepts or rejects.

## Core entities

| Entity | Responsibility |
| --- | --- |
| `RateLimiter` | Abstract base: owns the clock and the lock; `allow` reads the time and delegates to `_allow`. |
| `TokenBucketLimiter` | Per key: token count and last refill time. |
| `FixedWindowLimiter` | Per key: window index and request count. |
| `SlidingWindowLogLimiter` | Per key: deque of accepted request timestamps. |
| `Clock` | Any callable returning seconds as a float. |

## Class diagram

```mermaid
classDiagram
    class RateLimiter {
        <<abstract>>
        -clock
        -lock
        +allow(key) bool
        #_allow(key, now) bool
    }
    class TokenBucketLimiter {
        -int capacity
        -float refill_rate
        -dict buckets
        +available_tokens(key) float
    }
    class FixedWindowLimiter {
        -int limit
        -float window_seconds
        -dict counters
    }
    class SlidingWindowLogLimiter {
        -int limit
        -float window_seconds
        -dict logs
    }
    RateLimiter <|-- TokenBucketLimiter
    RateLimiter <|-- FixedWindowLimiter
    RateLimiter <|-- SlidingWindowLogLimiter
```

## Main flow

```mermaid
sequenceDiagram
    participant C as Client
    participant R as RateLimiter
    participant K as Clock
    participant A as Algorithm state for key
    C->>R: allow(key)
    R->>R: acquire lock
    R->>K: now
    R->>A: refresh state using now
    Note over A: refill tokens, or roll the window, or drop expired timestamps
    alt quota available
        R->>A: consume one unit
        R-->>C: True
    else quota exhausted
        R-->>C: False
    end
    R->>R: release lock
```

## Algorithm comparison

`limit` is the number of requests allowed per `window`; for the token bucket, `capacity` is the burst size and `refill_rate` the sustained rate.

| Algorithm | Burst behaviour | Memory per key | Accuracy | Typical use |
| --- | --- | --- | --- | --- |
| Token bucket | Allows a burst of up to `capacity`, then a steady `refill_rate` per second. Burst size and sustained rate are tuned separately. | O(1): two numbers. | Exact for its own definition; never more than `capacity + refill_rate * t` requests in any interval of `t` seconds. | Public APIs where short bursts are acceptable. |
| Fixed window counter | Up to `limit` at once; up to `2 * limit` in a short span straddling a window boundary. | O(1): window index and a counter. | Approximate: the boundary burst can double the intended rate. | Cheap quotas where a coarse bound is fine ("1000 per day"). |
| Sliding window log | Up to `limit` at once, and never more than `limit` in any trailing window. | O(limit): one timestamp per accepted request. | Exact. | Low limits that must be strict (login attempts, password resets). |

The tests demonstrate the difference directly: `test_fixed_window_allows_double_burst_across_boundary` shows ten requests accepted within one second at a limit of five per ten seconds, and `test_sliding_log_blocks_the_boundary_burst` shows the sliding log rejecting the same pattern.

## Key design decisions and trade-offs

| Decision | Pattern | Why | Trade-off |
| --- | --- | --- | --- |
| Common `RateLimiter` base with `allow(key)` | Strategy | Callers (middleware, a gateway) depend on one method and the algorithm is chosen by configuration. | Algorithm-specific extras such as `available_tokens` are not on the interface. |
| `allow` takes the lock and reads the clock, then calls `_allow(key, now)` | Template Method | Locking and time handling are written once; each algorithm is pure state arithmetic and cannot forget the lock. | One lock per limiter instance rather than per key. |
| Injected clock | Dependency injection | Tests advance a fake clock; no sleeping. `time.monotonic` is the default because wall-clock time can jump. | - |
| Lazy refill in the token bucket | - | Tokens are recomputed from elapsed time on each call, so no background thread or timer is needed. | State for an idle key is stale until its next request, which is harmless. |
| Fixed windows aligned to multiples of the window size | - | The window index is one integer division; no per-key start time. | Every key resets at the same instant, which can synchronise client retries. |
| Sliding log records only accepted requests | - | A client that keeps hammering does not extend its own lock-out, and memory stays bounded by `limit`. | "Penalise abusers" behaviour needs a separate policy. |
| Token counts are floats | - | Fractional refill is natural and tokens are not money. | Tiny rounding error is possible with awkward rates; it never exceeds one request. |
| A clock that moves backwards adds no tokens | Defensive | Elapsed time is clamped at zero. | - |

## Complexity

| Operation | Token bucket | Fixed window | Sliding window log |
| --- | --- | --- | --- |
| `allow` time | O(1) | O(1) | O(1) amortised (each timestamp is appended once and popped once) |
| Memory per key | O(1) | O(1) | O(limit) |

## Concurrency considerations

- Every algorithm is a read-modify-write on per-key state ("is there quota? then consume it"). Without a lock two threads can both see the last token and both proceed. `allow` holds a `threading.Lock` for the whole decision; the thread-safety test fires 1600 calls from eight threads at a limit of 100 and asserts exactly 100 succeed.
- One lock per limiter is the simplest correct choice. Under heavy contention, use lock striping: an array of locks indexed by `hash(key) % N`, so different keys rarely contend.
- The critical section does no I/O and is a few arithmetic operations, so the lock is held very briefly.
- Across processes the same atomicity must come from the shared store, for example a single atomic script in an in-memory data store that reads, updates and returns the decision in one step.

## How an interviewer extends this

| Follow-up | How the design accommodates it |
| --- | --- |
| Sliding window counter (approximate, O(1) memory) | Add a fourth subclass that keeps the current and previous window counts and weights the previous one by overlap. |
| Leaky bucket | Another subclass; the state is a queue level and a last-leak time, the same shape as the token bucket. |
| Different limits per customer tier | Pass a `limits_for(key)` callable to the constructor and look the limit up inside `_allow`. |
| Tell the client when to retry | Return a small result object with `allowed` and `retry_after` instead of a bool; each algorithm can compute it from its state. |
| Memory growth from millions of keys | Store per-key state in a bounded map such as the [LRU cache](../lru-cache/README.md), or sweep idle keys periodically. |
| Distributed limiting | Move per-key state behind a storage interface; the in-memory dict is one implementation, a shared store with atomic updates is another. |
| Combine limits (10 per second and 1000 per hour) | A composite limiter holding several `RateLimiter` instances that allows only if all allow. |

## Run the tests

From the repository root:

```bash
.venv/bin/pytest content/system-design/lld-machine-coding/rate-limiter -q
```
