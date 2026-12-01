# Case Study: URL Shortener

> This is an interview-style reference design for a URL shortening service. It is not a description of how any real company's system works. Every scale number below is an assumption chosen for the exercise.

Related reading: [trade-off matrices](../trade-off-matrices.md) for ID generation, caching strategies and key-value storage.

## 1. Problem statement and clarifying questions

Design a service that turns a long URL into a short link and redirects anyone who opens the short link to the original URL.

Questions to ask before designing:

- How long may the short code be, and which characters are allowed?
- Do links expire? Can the owner delete or edit a link?
- Are custom aliases (user-chosen codes) required?
- Should the same long URL always map to the same short code, or is a new code per request fine?
- Is click analytics in scope, and how fresh must it be?
- Must codes be hard to guess, or is sequential acceptable?

## 2. Requirements

### Functional

- Create a short link for a long URL, with an optional custom alias and an optional expiry.
- Redirect a short link to its long URL.
- The owner can delete a link.
- Record click events for analytics, asynchronously.

### Non-functional

- Redirect latency under 50 ms at p99 at the service, excluding client network time.
- Redirect availability 99.99 percent. Creation may be less available than redirection.
- A code maps to exactly one URL and that mapping never changes silently. No two links share a code.
- Codes are not enumerable: knowing one code must not reveal its neighbours.
- Read-heavy: about 100 redirects per creation.

### Out of scope

- User accounts and billing, link preview pages, the analytics dashboard, malware scanning internals (treated as a call to an external checker).

## 3. Back-of-the-envelope estimation

All inputs are assumptions for this exercise, not real company figures.

| Input (assumed) | Value |
|---|---|
| New links per month | 100 million |
| Read-to-write ratio | 100 to 1 |
| Retention | 5 years |
| Stored size per link (code, URL, metadata, index) | 500 bytes |
| Peak-to-average ratio | 5 |
| Code alphabet and length | base62, 7 characters |

Arithmetic:

- Creations: 100,000,000 / (30 x 86,400 s) = 100,000,000 / 2,592,000 = about 39 per second on average, about 190 at peak.
- Redirects: 39 x 100 = about 3,900 per second on average, about 19,000 at peak.
- Links after 5 years: 100,000,000 x 12 x 5 = 6 billion.
- Storage: 6,000,000,000 x 500 bytes = 3 TB, about 9 TB with three replicas.
- Code space: 62^7 = about 3.5 x 10^12. Used fraction after 5 years: 6 x 10^9 / 3.5 x 10^12 = about 0.17 percent.
- Redirects per day: 3,900 x 86,400 = about 337 million. If 20 percent of links receive 80 percent of traffic, caching the hot mappings for one day's active links, say 60 million entries x 500 bytes = 30 GB, fits on a small cache cluster.
- Click events: 337 million per day x 200 bytes = about 67 GB per day into the analytics pipeline.

What the numbers say: the data is small (3 TB) and the write rate is trivial. The design effort goes into a very fast, very available read path and into generating unique, non-guessable codes without coordination on the hot path.

## 4. API design

```text
POST /v1/links
  headers: Authorization, Idempotency-Key
  body: { long_url, custom_alias?, expires_at? }
  201:  { code: "aZ3kP9q", short_url: "https://short.example/aZ3kP9q", expires_at }
  409:  custom alias already taken
  422:  invalid or blocked URL

GET /{code}
  302:  Location: <long_url>       Cache-Control: private, max-age=0
  404:  unknown code
  410:  expired or deleted

DELETE /v1/links/{code}            -> 204
GET    /v1/links/{code}            -> metadata for the owner
```

Redirect status code: 301 (permanent) lets browsers cache the redirect, which removes load but hides later clicks from analytics and makes deletion ineffective for cached clients. 302 (temporary) sends every click through the service. This design uses 302 because analytics and deletability are requirements.

## 5. Data model and storage choice

The only hot query is "get long URL by code". There are no joins and no range scans on the redirect path, so a replicated key-value or wide-column store partitioned by hash of the code fits. A relational database would also hold 3 TB comfortably with sharding. The key-value choice is made for simple horizontal scaling and multi-region replication of a read-mostly dataset.

```text
link (partition key: code)
  code          string   PK
  long_url      string
  owner_id      string
  created_at    timestamp
  expires_at    timestamp NULL
  status        ACTIVE | DELETED | BLOCKED

link_by_owner (partition key: owner_id, clustering: created_at DESC)   // for "my links"
  owner_id, created_at, code

counter_range (in a strongly consistent store)
  allocator_id, range_start, range_end
```

| Data | Store | Why |
|---|---|---|
| Code to URL mapping | Replicated key-value or wide-column store | Point lookups, simple scaling, tunable consistency |
| Hot mappings | In-memory cache cluster plus a small in-process cache | Most redirects served without touching the database |
| Range allocation | Consensus-backed coordination store | Ranges must never be handed out twice |
| Click events | Event stream, then a columnar analytics store | High-volume append, aggregated offline |

Creation uses a conditional write, "insert if the code does not exist", so that even a bug in code generation cannot overwrite an existing mapping.

## 6. High-level architecture

```mermaid
flowchart LR
    User["Browser or app"] --> Edge["DNS and load balancer"]
    Edge --> Redirect["Redirect service (stateless)"]
    Edge --> Create["Link creation service (stateless)"]
    Redirect --> LocalCache["In-process cache"]
    Redirect --> Cache["Distributed cache"]
    Redirect --> LinkDB["Link store (replicated key-value)"]
    Redirect --> ClickStream["Click event stream"]
    ClickStream --> Analytics["Aggregation jobs and analytics store"]
    Create --> Safety["URL safety checker"]
    Create --> CodeGen["Code generator (leased counter range)"]
    CodeGen --> RangeStore["Range allocator (consensus store)"]
    Create --> LinkDB
    Create --> Cache
```

Redirect and creation are separate services so that the read path can be scaled, deployed and protected independently. A creation outage must not affect redirects.

## 7. Key flows: create and redirect

```mermaid
sequenceDiagram
    participant U as User
    participant C as Creation service
    participant G as Code generator
    participant D as Link store
    participant R as Redirect service
    participant K as Cache
    participant E as Click stream

    U->>C: POST links with long URL
    C->>C: Validate URL and check safety
    C->>G: Next id from leased range
    G-->>C: Numeric id
    C->>C: Scramble id and encode as base62 code
    C->>D: Insert if code is absent
    D-->>C: Written
    C-->>U: 201 with short URL

    U->>R: GET code
    R->>K: Lookup code
    alt cache hit
        K-->>R: Long URL
    else cache miss
        R->>D: Read link by code
        D-->>R: Long URL or not found
        R->>K: Store mapping or negative entry with TTL
    end
    R->>E: Append click event without waiting
    R-->>U: 302 redirect to long URL
```

## 8. Deep dives

### 8.1 Generating short codes

Requirements for a code: unique, short, generated at about 200 per second without a coordination round trip per request, and not guessable from other codes.

| Approach | Uniqueness | Coordination | Predictability | Issue |
|---|---|---|---|---|
| Hash of the long URL, truncated to 7 characters | Collisions are certain at scale because truncation discards most of the hash | A read before each write, and a retry with a salt on collision | Same URL gives the same code | Collision checks add latency and a race. Two users shortening the same URL share one link, which breaks ownership and deletion |
| Random 7-character string | Collision probability grows as the space fills, about 0.17 percent per attempt after 5 years | Conditional insert, retry on conflict | Unpredictable | Simple and acceptable. Needs the conditional write |
| Global counter encoded in base62 | Guaranteed | One increment per creation on a central store | Fully sequential, so links can be enumerated | A single point of contention and failure. Codes are guessable |
| Counter with leased ranges | Guaranteed | One call per range of, say, 100,000 ids | Sequential unless scrambled | Chosen, with scrambling |
| Pre-generated key pool | Guaranteed | A key service hands out batches of unused keys | Unpredictable | Works, but adds a service and a table of unused keys to manage |

Chosen design: leased counter ranges plus a bijective scramble.

1. Each creation-service instance asks the range allocator for a block, for example ids 4,200,000 to 4,299,999. The allocator records the new high-water mark through a consensus write, so no block is issued twice even after a failover.
2. The instance hands out ids from its block in memory. No network call is needed per link. If the instance crashes, the unused part of its block is lost. With a 3.5 x 10^12 space that waste is irrelevant.
3. The numeric id is passed through a keyed, invertible permutation over the 42-bit space (a small Feistel network, or multiplication by an odd constant modulo 2^42 followed by an XOR). Since 2^42 is about 4.4 x 10^12, which exceeds 62^7, any result that falls outside the code space is permuted again until it lands inside (cycle walking), which preserves the one-to-one mapping. Sequential ids then become codes that look random, yet the mapping stays collision-free.
4. The result is encoded in base62 and left-padded to 7 characters.

The scramble is obfuscation, not access control. A link that must stay private needs a longer random token and authorisation on access.

**Custom aliases** live in the same key space and use the same conditional insert. To stop them colliding with generated codes, generated codes are exactly 7 characters and custom aliases must be a different length or contain a character outside the generated alphabet, for example a hyphen.

**Same URL submitted twice:** a new code is issued each time, per owner. Deduplication within one owner is possible through a secondary index on `(owner_id, hash(long_url))` if the product wants it.

### 8.2 The redirect path: caching and consistency

Target: p99 under 50 ms and 19,000 requests per second at peak, with most requests concentrated on a small set of popular links.

- **Tier 1, in-process cache:** a few hundred thousand entries per instance with a TTL of about 60 seconds. It serves the very hottest links with no network call and protects the shared cache from a single viral link.
- **Tier 2, distributed cache:** cache-aside with a TTL of hours. A mapping never changes after creation, apart from deletion, so entries can live long.
- **Tier 3, link store:** read at a low consistency level from a local-region replica. A new link that has not reached this replica yet would return "not found", so creation writes at quorum and also warms the cache. That gives the creator read-your-writes in the region where the link was created.
- **Negative caching:** unknown codes are cached as "not found" with a short TTL of about 30 seconds. Otherwise a scan of random codes turns every request into a database read. A Bloom filter of existing codes in front of the store is an alternative that needs no entry per miss.
- **Stampede protection:** on a miss, concurrent requests for the same code share one database read (request coalescing).
- **Deletion and blocking:** the write updates the store, deletes the distributed cache key and publishes an invalidation event. In-process caches expire within their short TTL, so a deleted or blocked link can keep redirecting for up to about 60 seconds. If abuse takedowns must be faster, instances subscribe to the invalidation events.
- **Expiry:** checked on read from the `expires_at` field carried in the cache entry. A background job or a store TTL removes expired rows later.

### 8.3 Analytics without slowing redirects

The redirect handler appends a click event (code, timestamp, coarse location from the IP address, referrer, user agent class) to an in-memory buffer that is flushed to an event stream in batches. The redirect response does not wait for it.

- If the stream is unreachable, events are dropped after a bounded buffer fills. Losing a small fraction of click events is preferable to failing redirects. This is at-most-once delivery chosen on purpose.
- Stream consumers aggregate per code per minute into a columnar store. Counts shown to users lag by a minute or so.
- A per-link counter column updated on every redirect is rejected: it turns a read-only path into a write path and creates hot rows for popular links.

## 9. Bottlenecks, failure modes and mitigations

| Failure or bottleneck | Effect | Mitigation |
|---|---|---|
| Distributed cache outage | All redirects hit the store | In-process cache absorbs the hottest links. The store is sized for full peak read load. Request coalescing limits the damage |
| Viral link | One key receives a large share of traffic | In-process cache serves it locally. No shared hot key in the cache cluster |
| Random-code scanning | Database reads for non-existent codes | Negative caching or a Bloom filter. Rate limit per client (see [distributed rate limiter](distributed-rate-limiter.md)) |
| Range allocator unavailable | Instances cannot lease new blocks | Each instance leases the next block before the current one runs out. Creation continues for hours. Redirects are unaffected |
| Link store node failure | Reduced capacity | Replication factor 3. Reads use other replicas |
| Region failure | Regional traffic fails over | Link store replicated across regions. DNS or anycast shifts traffic. Counter ranges are global, so codes never collide across regions |
| Malicious destination URLs | Service used for phishing | Safety check at creation, periodic re-scan, `BLOCKED` status with an interstitial, abuse reporting |
| Click stream backlog | Analytics delayed | Bounded buffers and drop policy on the redirect side. Consumers scale on lag |
| Redirect loops to our own domain | Infinite redirects | Reject long URLs whose host is the shortener's own domain |

## 10. Trade-offs and alternatives rejected

| Decision | Chosen | Alternative rejected | Reason |
|---|---|---|---|
| Code generation | Leased counter ranges plus bijective scramble | Truncated hash of the URL | No collisions and no read-before-write. Hash truncation collides and merges links across owners |
| Coordination | One consensus write per 100,000 ids | Central counter increment per link | Removes a per-request dependency and a single point of failure |
| Redirect status | 302 | 301 | Keeps analytics accurate and deletion effective, at the cost of more requests |
| Storage | Replicated key-value store | Single relational database | Simple hash partitioning and multi-region reads. The data model has one access path |
| Read consistency | Local replica with cache, quorum write | Quorum reads everywhere | Mappings are immutable, so stale reads only affect brand-new links, which the creation path covers by warming the cache |
| Click counting | Asynchronous event stream, loss-tolerant | Synchronous counter update | Redirect latency and availability outrank analytics completeness |
| Service split | Separate redirect and creation services | One service | Independent scaling and failure isolation for the critical read path |
| Code length | 7 characters | 6 characters (about 5.7 x 10^10 codes) | 6 characters would be about 10 percent full after 5 years, which is too tight for growth and makes codes easier to guess |

## 11. How the answer changes by level

| Level | Expected |
|---|---|
| Intermediate (SDE-2) | States requirements and computes the code length from the key space. Proposes base62 encoding of an id or a hash with collision handling. Uses a database with a cache in front and explains 301 versus 302. |
| Senior (SDE-3) | Compares generation schemes and picks one with a clear uniqueness argument. Removes the central counter from the hot path with range leasing and addresses enumerability. Designs the multi-tier cache with negative caching and stampede protection. Keeps analytics off the redirect path and states its delivery guarantee. Uses conditional writes for aliases. |
| Staff | Designs for multi-region operation: global uniqueness without cross-region coordination, replication lag versus read-your-writes, and regional failover. Treats abuse as a first-class requirement (takedown latency, re-scanning, reputation). Sets SLOs separately for redirect and create, plans capacity for cache-loss scenarios, and discusses cost per billion redirects and the evolution towards custom domains and per-tenant isolation. |
