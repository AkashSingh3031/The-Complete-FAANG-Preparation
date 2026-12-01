# Case Study: Distributed Rate Limiter

> This is an interview-style reference design for a rate limiter that protects an API platform. It is not a description of how any real company's system works. Every scale number below is an assumption chosen for the exercise.

Related reading: [trade-off matrices](../trade-off-matrices.md) for key-value stores, consistent hashing and consistency models.

## 1. Problem statement and clarifying questions

Design a service that decides, for every incoming API request, whether it is within the caller's allowed rate. The limit must hold across a fleet of stateless gateway nodes, so a per-process counter is not enough.

Questions to ask before designing:

- What is being limited: user, API key, IP address, tenant, endpoint, or combinations?
- What kind of limit: steady rate with bursts, strict quota per window, or concurrency?
- How accurate must it be? Is admitting 1 percent extra acceptable? Is rejecting valid traffic acceptable?
- If the limiter's backing store is down, do we allow traffic (fail open) or block it (fail closed)?
- Single region or several? Is the limit global or per region?
- Where does it run: in the API gateway, as a sidecar, or as a library in each service?

## 2. Requirements

### Functional

- Enforce configurable limits per key, for example 100 requests per second with a burst of 200 per API key, and 10 per minute per user on the login endpoint.
- Support several rules per request. The request is allowed only if every rule allows it.
- Return HTTP 429 with `Retry-After` and remaining-quota headers on rejection.
- Rules change at runtime without a deploy.

### Non-functional

- Added latency: under 1 ms at p50 and under 5 ms at p99.
- Accuracy: no more than a few percent over the limit under concurrent traffic. Never unbounded.
- Availability: the limiter must not reduce the availability of the API. Default behaviour on limiter failure is fail open, with a local fallback limit.
- Scale horizontally with request rate and with the number of distinct keys.

### Out of scope

- Volumetric DDoS protection at the network layer, bot detection, billing-grade usage metering (which needs exact, durable counts) and per-request cost accounting.

## 3. Back-of-the-envelope estimation

All inputs are assumptions for this exercise, not real company figures.

| Input (assumed) | Value |
|---|---|
| Peak API requests | 1 million per second |
| Rules evaluated per request | 2 |
| Distinct active keys in any 1-minute window | 10 million |
| State per key (key string, tokens, timestamp, overhead) | 100 bytes |
| Sustainable operations per in-memory store node | 100,000 per second |
| Gateway nodes | 500 |

Arithmetic:

- Counter operations: 1,000,000 x 2 = 2 million per second at peak.
- Store nodes for throughput: 2,000,000 / 100,000 = 20 primaries. With 50 percent headroom = 30 primaries, each with a replica = 60 nodes.
- Memory: 10,000,000 keys x 2 rules x 100 bytes = 2 GB in total, about 67 MB per primary. Memory is not the constraint. Operations per second and network round trips are.
- Round-trip budget: an in-memory store call within one data centre is about 0.5 ms, which fits the p50 target only if there is exactly one round trip per request. Two rules must therefore be evaluated in one call.
- With local batching (section 8.3) where each gateway node leases 10 percent of a hot key's rate at a time, the store sees a small fraction of 2 million operations per second for hot keys.

What the numbers say: state is tiny, rate is high, and the latency budget allows one network hop at most. The design must make the check a single atomic server-side operation, and should avoid the hop altogether for the hottest keys.

## 4. API design

Internal RPC used by the gateway filter:

```text
rpc Check(CheckRequest) returns (CheckResponse)

CheckRequest {
  descriptors: [ { key: "api_key:abc123", rule_id: "default_per_key" },
                 { key: "user:42|route:/login", rule_id: "login_per_user" } ]
  cost: 1                       // tokens to consume, allows weighted requests
}

CheckResponse {
  allowed: bool
  limiting_rule_id: string      // which rule rejected, if any
  remaining: int                // minimum remaining across rules
  retry_after_ms: int
  reset_at_epoch_ms: int
}
```

Response headers to the API client:

```text
HTTP/1.1 429 Too Many Requests
Retry-After: 1
RateLimit-Limit: 100
RateLimit-Remaining: 0
RateLimit-Reset: 1
```

Rule management (control plane):

```text
PUT /v1/rules/{rule_id}
  body: { match: { route: "/login", method: "POST" }, key_by: ["user_id"],
          algorithm: "token_bucket", rate_per_sec: 0.1667, burst: 10 }
GET /v1/rules            -> full rule set with a version number
```

## 5. Data model and storage choice

| Data | Store | Key | Why |
|---|---|---|---|
| Bucket state | In-memory key-value store with server-side scripting, hash-partitioned cluster | `rl:{rule_id}:{key}` | Sub-millisecond atomic read-modify-write. State is small and disposable |
| Rules | Relational or document store, pushed to gateways | `rule_id` | Small, rarely changed, must be versioned and audited |
| Rule cache | In-process memory on each gateway | `rule_id` | Rule lookup must not cost a network call |
| Decision metrics | Metrics pipeline | rule, outcome | To tune limits and detect abuse |

Bucket record for the token bucket algorithm:

```text
rl:{rule_id}:{key} -> { tokens: float, last_refill_ms: int }     TTL = 2 x (burst / rate)
```

The TTL removes idle keys. A key that expires is equivalent to a full bucket, which is exactly the state an idle caller should have.

Durability is deliberately not required. If a store node loses its memory, every bucket on it resets to full, which admits at most one extra burst per key.

## 6. High-level architecture

```mermaid
flowchart LR
    Client["API client"] --> LB["Load balancer"]
    LB --> GW["API gateway nodes"]
    GW --> Filter["Rate limit filter (in process)"]
    Filter --> LocalCache["Local rule cache and token leases"]
    Filter --> Store["In-memory store cluster (hash partitioned)"]
    Filter -->|"allowed"| Backend["Backend services"]
    Filter -->|"rejected with 429"| Client
    Admin["Operator or tenant admin"] --> RuleAPI["Rule service (control plane)"]
    RuleAPI --> RuleDB["Rule DB"]
    RuleAPI -->|"push rule versions"| LocalCache
    Filter --> Metrics["Metrics and alerting"]
```

The limiter runs as a filter inside the gateway process instead of as a separate network service. A separate service would add a second hop (gateway to limiter, limiter to store). The filter talks to the store directly.

## 7. Key flow: rate-limit check

```mermaid
sequenceDiagram
    participant C as API client
    participant G as Gateway filter
    participant L as Local cache
    participant S as Store shard
    participant B as Backend

    C->>G: API request with credentials
    G->>L: Resolve matching rules and build keys
    L-->>G: Rules with rate and burst
    G->>S: Run atomic token bucket script for all keys
    S->>S: Refill by elapsed time then try to take tokens
    alt enough tokens
        S-->>G: Allowed with remaining tokens
        G->>B: Forward request
        B-->>G: Response
        G-->>C: 200 with rate limit headers
    else bucket empty
        S-->>G: Denied with retry after
        G-->>C: 429 with Retry-After
    else store timeout
        G->>L: Apply local fallback limit
        G->>B: Forward request if fallback allows
        B-->>G: Response
        G-->>C: Response
    end
```

## 8. Deep dives

### 8.1 Choosing the algorithm

| Algorithm | State per key | Burst behaviour | Accuracy | Notes |
|---|---|---|---|---|
| Fixed window counter | One counter | Up to 2 x limit across a window boundary | Poor at boundaries | Simplest: increment and expire |
| Sliding window log | A timestamp per request | No burst beyond the limit | Exact | Memory grows with the limit. Too costly for high limits |
| Sliding window counter | Two counters (current and previous window) | Smoothed | Approximate: assumes requests in the previous window were evenly spread | Good default for quota-style limits |
| Token bucket | Token count and last-refill time | Allows a burst up to bucket size, then the steady rate | Exact for its own definition | Two parameters map directly to "rate" and "burst" |
| Leaky bucket (as a queue) | Queue length and last-leak time | Smooths output to a constant rate | Exact | Delays instead of rejecting. Suits outbound shaping |

Token bucket is chosen as the default because clients are naturally bursty (page loads, batch jobs), and it lets the operator set the burst allowance separately from the sustained rate with constant state per key.

Token bucket decision, executed atomically on the store (pseudocode):

```text
function take(key, rate_per_ms, capacity, cost, now_ms):
    state = GET(key)                      # { tokens, last_refill_ms } or missing
    if state is missing:
        tokens = capacity
        last   = now_ms
    else:
        elapsed = max(0, now_ms - state.last_refill_ms)
        tokens  = min(capacity, state.tokens + elapsed * rate_per_ms)
        last    = now_ms

    if tokens >= cost:
        tokens  = tokens - cost
        allowed = true
        retry_after_ms = 0
    else:
        allowed = false
        retry_after_ms = ceil((cost - tokens) / rate_per_ms)

    SET(key, { tokens, last }, ttl = 2 * capacity / rate_per_ms)
    return (allowed, floor(tokens), retry_after_ms)
```

No background refill process exists. Tokens are computed lazily from elapsed time on each call.

### 8.2 Race conditions and atomicity

The naive implementation reads the bucket, computes in the gateway, and writes it back. With two gateways handling requests for the same key concurrently:

1. Gateway A reads `tokens = 1`.
2. Gateway B reads `tokens = 1`.
3. Both decide "allowed" and both write `tokens = 0`.

Two requests were admitted for one token. Under load, a limit of 100 per second can admit several times that. Fixes, in order of preference:

| Approach | How | Cost |
|---|---|---|
| Server-side script | The whole `take` function runs inside the store as one script. A single-threaded store executes scripts one at a time, so the read-modify-write is atomic | One round trip. The script must be short because it blocks other commands on that shard |
| Atomic primitive | For counter algorithms, use an atomic increment and compare the returned value | One round trip. Works for fixed and sliding window counters, not directly for token bucket |
| Optimistic transaction | Watch the key, compute on the client, commit only if unchanged, retry on conflict | Two or more round trips, and retry storms on hot keys |
| Distributed lock per key | Acquire a lock, read, write, release | Several round trips and a lock that can be lost on timeout. Rejected |

Further correctness details:

- **Multiple rules in one request:** all keys for a request are evaluated in one script call so that tokens are not taken from rule 1 when rule 2 rejects. In a hash-partitioned cluster a script can only touch keys on one shard, so related keys share a hash tag (for example the tenant id) to co-locate them. If they cannot be co-located, check the most restrictive rule first and accept that a rejected request may have consumed a token from an earlier rule.
- **Clocks:** if each gateway passes its own `now_ms`, clock skew between gateways makes `elapsed` negative or too large. Use the store's clock inside the script, or clamp `elapsed` at zero as shown and keep gateway clocks synchronised.
- **Replication lag:** if a primary fails before replicating recent decrements, the promoted replica has slightly more tokens. The error is bounded by one burst and is acceptable here.
- **Retries:** a gateway that times out and retries the script may take two tokens for one request. That errs on the side of limiting and is acceptable. Limits are not billing.

### 8.3 Avoiding a store round trip for hot keys

At 2 million operations per second, the store cluster is the main cost and the main shared dependency. Two techniques reduce reliance on it.

**Token leasing (local batching).** Instead of taking one token per request, a gateway node takes a batch of tokens for a key (for example 10 percent of one second's rate) and serves requests from that local allowance until it is used up or a short lease time passes.

- Store operations for a key drop from one per request to one per batch.
- Accuracy cost: tokens leased to a node that then receives no more traffic for that key are wasted until the lease expires, so the effective limit can be slightly lower than configured, and a burst can be slightly uneven across nodes. Unused tokens can be returned on lease expiry.
- Applied only to keys whose observed rate is high. Low-rate keys use the direct path, where exactness matters more and cost is negligible.

**Local-only approximation.** Each of N gateway nodes enforces `limit / N` locally with no shared state. This is cheap and has no dependency, but it is inaccurate when the load balancer does not spread a key's traffic evenly, and N changes with autoscaling. It is used here only as the fallback when the store is unreachable.

### 8.4 Multi-region limits

| Option | Behaviour | When to use |
|---|---|---|
| Independent limit per region | Each region enforces the full limit. A caller using R regions gets up to R x limit | Default. Simple, no cross-region latency |
| Split quota per region | Each region gets a share of the global limit, adjusted periodically from observed usage | When a global cap matters and traffic distribution is fairly stable |
| Global counter with asynchronous sync | Regions exchange consumed counts every few hundred milliseconds | Soft global limits with bounded overshoot |
| Single global store | Every check crosses regions | Rejected: breaks the latency budget and couples all regions to one failure domain |

## 9. Bottlenecks, failure modes and mitigations

| Failure or bottleneck | Effect | Mitigation |
|---|---|---|
| Store shard unavailable | Checks for its keys time out | Tight client timeout (a few milliseconds), circuit breaker, fail open with a local per-node fallback limit. Alert, because protection is weakened |
| Store slow but not down | Adds latency to every API call | Same timeout and breaker. Hedging is not used because it would double the load |
| Hot key (one tenant sends most traffic) | One shard saturates | Token leasing for hot keys. Reject early at the gateway once a key is known to be over its limit, caching the denial until `retry_after` |
| Very large number of keys from an attacker (random IPs or keys) | Memory growth | TTL on every key. Limit by coarser keys (subnet, tenant) first. Cap on tracked keys per tenant |
| Rule push fails | Gateways use stale rules | Rules are versioned. Gateways keep the last good version and report their version. Alert on skew |
| Bad rule deployed (limit set to zero) | Self-inflicted outage | Validation, staged rollout, shadow mode that logs would-be rejections before enforcing, fast rollback |
| Gateway node restart | Local leases lost | Leases are short. Lost tokens only make the limit slightly stricter for a moment |
| Retry storms from rejected clients | Sustained overload | `Retry-After` header, and document exponential backoff with jitter for clients |
| Fail-open exploited during an outage | Backends exposed | Backends keep their own concurrency limits and load shedding. The rate limiter is one layer, not the only one |

## 10. Trade-offs and alternatives rejected

| Decision | Chosen | Alternative rejected | Reason |
|---|---|---|---|
| Algorithm | Token bucket | Fixed window counter | Fixed window admits twice the limit across a boundary and has no explicit burst control |
| Atomicity | Server-side script, one round trip | Client-side read then write, or locks | The client-side version has a lost-update race. Locks add round trips and failure modes |
| Placement | Filter inside the gateway | Separate limiter microservice | Removes one network hop from every request |
| State store | In-memory, non-durable, replicated | Durable database | Durability is not needed. The latency budget rules out disk-bound stores |
| Failure policy | Fail open with local fallback | Fail closed | A limiter outage must not become an API outage. Sensitive endpoints such as login can be configured to fail closed |
| Accuracy | Bounded approximation with leases for hot keys | Exact global counting | Exactness costs a round trip per request on the keys with the most traffic |
| Multi-region | Per-region limits by default | Single global store | Latency and blast radius |
| Partitioning | Consistent hashing of the key across shards | One large node | Throughput exceeds one node, and resharding must move few keys |
| Rejection response | 429 with `Retry-After` | Silently delaying requests | Holding connections consumes gateway capacity. Explicit rejection lets clients back off |

## 11. How the answer changes by level

| Level | Expected |
|---|---|
| Intermediate (SDE-2) | Explains at least two algorithms and their burst behaviour. Recognises that per-node counters do not work behind a load balancer and moves state to a shared in-memory store with TTLs. Returns 429 with headers. |
| Senior (SDE-3) | Chooses token bucket with reasons and writes the lazy refill logic. Identifies the read-modify-write race and fixes it with an atomic server-side script. Sizes the store from operations per second, handles multiple rules per request and clock skew, and defines fail-open behaviour with timeouts and a fallback. |
| Staff | Places rate limiting within a layered overload-protection strategy (edge limits, per-tenant quotas, service-level load shedding, backend concurrency limits). Designs token leasing and quantifies its accuracy cost. Covers multi-region quota allocation, safe rule rollout with shadow mode, tenant fairness and noisy-neighbour isolation, and observability that tells legitimate growth from abuse. Explains when limits should become adaptive, driven by backend health instead of static numbers. |
