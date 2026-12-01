# Trade-off Matrices for High-Level Design

Decision tables for the choices that come up in almost every HLD round. Each matrix is followed by "choose X when" rules. Use them to justify a decision out loud in one or two sentences, then move on. The interviewer is scoring the reasoning, not the product name.

Conventions used below:

- "Latency" means request latency seen by the caller. "Throughput" means sustained operations per second.
- Every entry describes the typical default behaviour of a class of systems. Most real products are tunable and can be configured to sit in a different cell.

## Contents

1. [Storage: SQL vs NoSQL families](#1-storage-sql-vs-nosql-families)
2. [Consistency models](#2-consistency-models)
3. [Replication topologies](#3-replication-topologies)
4. [Partitioning strategies](#4-partitioning-strategies)
5. [Caching: population, eviction, invalidation](#5-caching-population-eviction-invalidation)
6. [Synchronous vs asynchronous communication](#6-synchronous-vs-asynchronous-communication)
7. [Message delivery semantics](#7-message-delivery-semantics)
8. [Push vs pull: fan-out on write vs fan-out on read](#8-push-vs-pull-fan-out-on-write-vs-fan-out-on-read)
9. [CAP and PACELC](#9-cap-and-pacelc)
10. [Load balancing algorithms](#10-load-balancing-algorithms)
11. [ID generation](#11-id-generation)
12. [Client-server realtime transport](#12-client-server-realtime-transport)

---

## 1. Storage: SQL vs NoSQL families

| Family | Data model | Query flexibility | Transactions | Horizontal scaling | Typical weakness | Example class |
|---|---|---|---|---|---|---|
| Relational | Normalised tables, foreign keys | Highest: joins, ad hoc filters, secondary indexes | Multi-row ACID on one node | Read replicas are easy. Write scaling needs manual sharding or a distributed SQL engine | Cross-shard joins and transactions are expensive | PostgreSQL, MySQL, distributed SQL |
| Key-value | Opaque value by primary key | Lowest: get, put, delete by key | Usually single-key atomic operations | Excellent: hash partition by key | No range scans or secondary access paths unless added by hand | Redis, DynamoDB-style stores, Memcached |
| Document | Self-contained JSON-like documents | Medium: query and index fields inside a document | Single-document atomic. Multi-document support varies | Good: shard by document key | Duplicated data must be kept in sync by the application | MongoDB-style stores |
| Wide-column | Rows grouped by partition key, sorted by clustering key | Low to medium: fast only along the declared key order | Single-partition atomic. Lightweight compare-and-set at extra cost | Excellent for writes: LSM storage plus hash partitioning | Queries must be known up front. One table per access pattern | Cassandra-style, Bigtable-style stores |
| Graph | Nodes and edges with properties | High for traversals, low for bulk aggregation | Usually ACID on one node | Hard: graph partitioning cuts edges | Deep traversals across shards are slow | Neo4j-style stores |

Choose **relational** when:

- Correctness depends on multi-row invariants (balances, inventory, unique bookings).
- Access patterns are not fully known and ad hoc queries or joins are likely.
- The dataset fits one primary plus replicas, or a clean shard key exists (tenant, user, city).

Choose **key-value** when:

- Every hot-path access is by exact key and the value is small (sessions, counters, short-URL lookup, rate-limit buckets).
- Sub-millisecond to low single-digit millisecond latency matters more than query power.

Choose **document** when:

- An entity is read and written as a whole and its shape varies (product catalogue, user profile, configuration).
- Relationships between entities are few, so joins are rare.

Choose **wide-column** when:

- The write rate is very high and data is naturally a time-ordered series per key (chat history per conversation, events per device, feed per user).
- Queries are "all rows for partition P in clustering order, newest first" and can be designed before the schema.

Choose **graph** when:

- The core query is a multi-hop traversal (friends of friends, fraud rings, dependency chains) and the graph fits a single cluster. For one-hop adjacency lists at very large scale, a wide-column or key-value adjacency table is usually simpler.

---

## 2. Consistency models

| Model | Guarantee to the reader | Cost | Availability under partition | Anomalies still possible | Typical mechanism |
|---|---|---|---|---|---|
| Strong (linearizable) | Every read sees the latest acknowledged write. Operations appear in one global order | Highest latency: quorum or leader round trip on each operation | Minority side must reject requests | None at the single-object level | Consensus (Raft, Paxos), synchronous replication |
| Bounded staleness | Reads lag writes by at most T seconds or K versions | Medium: replicas serve reads if within the bound | Degrades to unavailable when the bound cannot be met | Stale reads inside the bound | Replica lag tracking, read timestamps |
| Causal | If A caused B, everyone sees A before B. Includes read-your-writes for a session | Medium: must carry and compare version metadata | Can stay available | Concurrent writes may be seen in different orders by different readers | Version vectors, session tokens, hybrid logical clocks |
| Eventual | Replicas converge if writes stop | Lowest latency: any replica answers | Fully available | Stale reads, lost updates under last-write-wins, reordered events | Asynchronous replication, anti-entropy, read repair |

Choose **strong** when:

- A stale read causes an irreversible wrong action: double spend, double booking, granting a lock twice, electing two leaders.
- The object is small and contended (driver assignment, seat, idempotency record).

Choose **bounded staleness** when:

- Readers can tolerate a known delay, and the bound can be stated as a product requirement ("dashboards are at most 5 seconds behind").

Choose **causal** when:

- Users interact with their own writes and with replies (comments, chat threads, collaborative editing) and must never see an effect before its cause.

Choose **eventual** when:

- The data is advisory or self-correcting (like counts, view counts, presence, search suggestions) and write availability across regions matters.
- A merge rule exists that makes conflicts harmless (counters, sets, last-write-wins on a field no one edits concurrently).

---

## 3. Replication topologies

| Topology | Write path | Conflicts | Read scaling | Failover | Best fit |
|---|---|---|---|---|---|
| Single-leader | All writes go to one leader, then to followers synchronously or asynchronously | None: the leader orders all writes | Followers serve reads with replication lag | Promote a follower. Asynchronous followers may lose the last writes | Most OLTP workloads in one region |
| Multi-leader | Each region or node accepts writes and replicates to the others asynchronously | Possible: concurrent writes to the same row need a resolution rule | Local reads in every region | No promotion needed. Each leader keeps working | Multi-region writes, offline-capable clients |
| Leaderless (quorum) | Client or coordinator writes to N replicas and waits for W acknowledgements. Reads wait for R | Possible: resolved by versions, read repair or merge | Any replica. R + W > N gives overlap of read and write sets | No failover step. Tolerates up to N - W write failures | High write availability, simple key access |

Notes that are often missed:

- R + W > N guarantees that read and write quorums overlap. It does not by itself give linearizability, because sloppy quorums, concurrent writes and partial write failures can still expose stale or conflicting values.
- Synchronous replication to at least one follower trades write latency for zero data loss on leader failure.
- Reading from asynchronous followers breaks read-your-writes unless the client is pinned to the leader for a short time after writing or sends a version token.

Choose **single-leader** when:

- You need transactions and constraints, and one region's write latency is acceptable to all users.
- The write rate fits one node per shard.

Choose **multi-leader** when:

- Users in several regions need low write latency and can keep working during an inter-region partition.
- Conflicts are rare or mergeable, for example each row is owned by one user who writes from one region at a time.

Choose **leaderless** when:

- The workload is key-value shaped with very high write volume and any node failing must not block writes.
- The application can tolerate or merge sibling versions.

---

## 4. Partitioning strategies

| Strategy | How a key maps to a shard | Range scans | Skew risk | Rebalancing cost | Operational note |
|---|---|---|---|---|---|
| Range | Sorted key ranges, each owned by a shard | Efficient | High for monotonic keys such as timestamps: all writes hit the last range | Split or merge ranges. Moves only the affected range | Needs a range map and automatic splitting |
| Hash (modulo N) | hash(key) mod N | Not supported | Low for uniform keys | Changing N remaps almost every key | Simple. Acceptable only if N never changes |
| Consistent hashing | Key and nodes are placed on a ring. A key belongs to the next node clockwise. Virtual nodes smooth the load | Not supported | Low with enough virtual nodes. Hot single keys remain hot | Adding or removing a node moves about 1/N of keys | Standard for caches and leaderless stores |
| Directory (lookup) | A lookup service maps key or tenant to shard explicitly | Depends on the shard's own layout | Controlled by hand: large tenants get dedicated shards | Move one tenant at a time by updating the directory | The directory is a critical dependency and must be cached and highly available |

Choose **range** when:

- Queries scan ordered intervals (time windows, alphabetical prefixes) and the leading key component is not monotonic, or is prefixed by a hash or tenant id to spread writes.

Choose **hash modulo N** when:

- The shard count is fixed for the life of the system, or you pre-create many logical shards (for example 1024) and map them onto physical nodes through a small table. That combination is really directory partitioning over hashed buckets.

Choose **consistent hashing** when:

- Nodes join and leave routinely (cache fleets, stateful gateways, stream consumers) and the cost of moving data must be proportional to the change.

Choose **directory** when:

- Tenants differ in size by orders of magnitude, or data residency rules require placing specific tenants in specific regions.

Hot-key handling applies to every strategy: split the key with a suffix (key plus a random bucket) and merge on read, cache the hot key in front, or isolate it on a dedicated shard.

---

## 5. Caching: population, eviction, invalidation

### 5.1 Population and write strategies

| Strategy | Read path | Write path | Consistency | Failure behaviour | Main risk |
|---|---|---|---|---|---|
| Cache-aside (lazy loading) | Application reads cache. On a miss it reads the database and populates the cache | Application writes the database, then deletes the cache key | Stale until delete or TTL. A race can re-populate an old value | Cache outage falls back to the database | Thundering herd on a hot miss. Stale-set race between a reader and a writer |
| Read-through | Cache library or service loads from the database on a miss | Same as cache-aside, or combined with write-through | Same as cache-aside | Application depends on the cache layer being reachable | Loader logic is hidden in the cache layer |
| Write-through | Reads are served from the cache | Write goes to the cache, which synchronously writes the database | Cache and database agree after each successful write | Writes fail if either store fails | Higher write latency. Cache holds data that may never be read |
| Write-behind (write-back) | Reads are served from the cache | Write is acknowledged from the cache. The database is updated asynchronously in batches | Database lags the cache | Acknowledged writes are lost if the cache node dies before flushing | Durability and ordering of the flush queue |

Choose **cache-aside** when:

- The workload is read-heavy, a brief staleness window is acceptable, and the system must survive a cache outage.
- Prefer "delete on write" to "update on write": deleting avoids two concurrent writers leaving the older value in the cache.

Choose **read-through** when:

- Many services read the same entities and you want one shared loading and stampede-protection implementation.

Choose **write-through** when:

- Data is read soon after it is written and readers must not see a miss or an old value (session state, user settings).

Choose **write-behind** when:

- Writes are very frequent, can be coalesced, and losing the last few seconds is acceptable (view counters, last-seen timestamps, game scores).

### 5.2 Eviction policies

| Policy | Evicts | Good for | Weakness |
|---|---|---|---|
| LRU | Least recently used entry | General workloads with temporal locality | A one-off scan can flush the hot set |
| LFU | Least frequently used entry | Stable popularity distributions | Slow to forget items that used to be popular unless counts decay |
| FIFO | Oldest inserted entry | Very simple caches | Ignores access pattern |
| TTL | Entries older than a fixed lifetime | Bounding staleness | Not a memory bound on its own. Combine with LRU or LFU |
| Random | A random entry | Very low overhead | Unpredictable hit rate |

- Choose LRU by default. Choose LFU with decay when a small set of keys is persistently hot and scans are common.
- Always set a TTL in addition to a size-based policy, so a missed invalidation heals itself.
- Add jitter to TTLs so that keys written together do not expire together.

### 5.3 Invalidation approaches

| Approach | Mechanism | Staleness window | Cost | Failure mode |
|---|---|---|---|---|
| TTL only | Entry expires after a fixed time | Up to the TTL | None on the write path | Stale reads are the normal case |
| Explicit delete on write | Writer deletes the key after committing | Milliseconds, if the delete succeeds | One extra call per write | A lost delete leaves stale data until the TTL |
| Change-data-capture | A consumer tails the database log and deletes or updates keys | Replication lag of the consumer | A pipeline to operate | Consumer lag extends staleness. No write is missed |
| Versioned keys | Key includes a version or content hash. Writers publish a new version | None for readers that know the new version | Old versions occupy memory until evicted | Readers must learn the current version from somewhere |

- Choose TTL only for data that is advisory. Choose explicit delete plus TTL as the default for entity caches.
- Choose change-data-capture when several writers or services modify the same tables and cannot all be trusted to invalidate.
- Choose versioned keys for immutable or published artefacts such as static assets, compiled configuration and CDN objects.
- Protect against stampedes with request coalescing (one loader per key), a short lock or lease on the key, or serving stale content while one caller refreshes.

---

## 6. Synchronous vs asynchronous communication

| Style | Coupling | Latency profile | Back-pressure | Ordering and replay | Typical use |
|---|---|---|---|---|---|
| REST over HTTP | Caller waits. Both sides must be up | One round trip. Text payloads are larger | Caller gets errors or timeouts and must retry | None | Public APIs, CRUD on resources, browser clients |
| gRPC | Caller waits. Strong typed contract from an interface definition | Lower overhead: binary encoding, multiplexed HTTP/2 streams | Deadlines propagate. Streaming supports flow control | None, except within one stream | Internal service-to-service calls, bidirectional streaming |
| Message queue | Producer and consumer are decoupled in time | Producer returns after enqueue. End-to-end delay depends on the consumer | The queue absorbs bursts. Depth is the signal for scaling | Per-queue or per-group order at best. A message is removed after acknowledgement | Background jobs, task distribution, retries with a dead-letter queue |
| Event stream (log) | Producers and many independent consumer groups are decoupled | Producer returns after append. Consumers read at their own pace | The log retains data. Slow consumers lag without blocking others | Total order per partition. Consumers can rewind and replay | Fan-out of facts to many systems, change-data-capture, stream processing |

Choose **REST** when:

- The client is external or a browser, and cacheability, tooling and simplicity matter more than raw efficiency.

Choose **gRPC** when:

- Both ends are services you own, call volume is high, and you want generated clients, deadlines and streaming.

Choose a **message queue** when:

- Work can finish after the user's request returns, each task should be handled by exactly one worker, and failed tasks need retry and dead-lettering.

Choose an **event stream** when:

- Several consumers need the same events independently, order per key matters, or you need to rebuild a downstream store by replaying history.

Rule of thumb: keep the user-facing request synchronous only up to the point where the result is durably recorded, then hand everything else to asynchronous consumers.

---

## 7. Message delivery semantics

| Semantics | How it is achieved | Loss | Duplicates | Cost | Fits |
|---|---|---|---|---|---|
| At-most-once | Send without retry, or acknowledge before processing | Possible | None | Lowest | Metrics samples, location pings, presence heartbeats |
| At-least-once | Retry until acknowledged. Acknowledge only after processing | None, while the broker is durable | Possible on timeout, crash or rebalance | Moderate | Almost all business events |
| Effectively-once | At-least-once delivery plus an idempotent consumer or a transactional write of result and offset | None | Delivered more than once, applied once | Dedup state or transactions | Payments, inventory, counters that must be exact |

How to make a consumer idempotent:

| Technique | Mechanism | State required |
|---|---|---|
| Idempotency key | Producer attaches a unique id. Consumer inserts it under a unique constraint in the same transaction as the side effect | Key table with a retention window |
| Natural idempotence | The operation sets absolute state ("set status to SHIPPED") instead of applying a delta | None |
| Conditional write | Apply only if the stored version or sequence is lower than the message's | A version column per entity |
| Transactional outbox | Write the business row and the outgoing event in one database transaction. A relay publishes the event later | Outbox table and relay |
| Offset stored with result | Store the consumed offset in the same transaction as the derived data | Offset column in the sink |

Choose **at-most-once** when:

- A newer message supersedes the lost one within seconds and retries would only add load.

Choose **at-least-once** when:

- Losing a message is unacceptable and the handler is naturally idempotent or duplicates are harmless.

Choose **effectively-once** when:

- A duplicate has a real cost (charging twice, sending two notifications, decrementing stock twice). Remember that end-to-end exactly-once delivery across independent systems is not achievable: the guarantee always comes from deduplication at the receiver.

---

## 8. Push vs pull: fan-out on write vs fan-out on read

| Approach | Write cost | Read cost | Freshness | Storage | Breaks down when |
|---|---|---|---|---|---|
| Fan-out on write (push) | O(followers) inserts per post | O(1): read a precomputed list | Near real time after the fan-out completes | One timeline entry per follower per post | An author has millions of followers: write amplification and lag |
| Fan-out on read (pull) | O(1): store the post once | O(followees) queries merged per read | Always current | Posts only | A reader follows thousands of accounts: slow reads |
| Hybrid | Push for ordinary authors, skip push for very large accounts | Read the precomputed list and merge in recent posts from followed large accounts | Near real time | Bounded | Needs a threshold and two code paths |

Choose **fan-out on write** when:

- Reads greatly outnumber writes, follower counts are bounded, and read latency is the product's key metric.

Choose **fan-out on read** when:

- Most recipients are inactive, content changes or is deleted often, or ranking is so personalised that a precomputed list would be discarded anyway.

Choose **hybrid** when:

- The follower distribution is heavy-tailed. Push to active followers of ordinary accounts, pull from large accounts at read time, and skip precomputation for inactive users.

The same matrix applies to notifications (push each one vs compute a badge on open), search indexing (index on write vs scan on read) and materialised views in general.

---

## 9. CAP and PACELC

CAP: when a network partition (P) occurs, a system must choose between consistency (C: linearizable reads and writes) and availability (A: every non-failed node answers). Without a partition there is no CAP choice to make, which is why PACELC adds the second half: if Partition then Availability or Consistency, Else Latency or Consistency.

| PACELC class | During a partition | In normal operation | Example system classes (typical default configuration) | Typical use |
|---|---|---|---|---|
| PC / EC | Minority side refuses requests | Pays quorum or synchronous replication latency for consistency | Consensus-based stores for coordination, distributed SQL with synchronous replication | Locks, leader election, ledgers, metadata |
| PA / EL | Every side keeps accepting requests | Answers from the nearest replica | Leaderless quorum stores with low consistency levels, multi-leader setups, DNS, CDN caches | Shopping carts, feeds, session data, counters |
| PA / EC | Stays available and may diverge | Consistent while healthy | Single-leader stores with automatic failover and asynchronous replication | General OLTP that accepts a small loss window on failover |
| PC / EL | Gives up availability to keep its ordering guarantee | Serves possibly stale local replicas for speed | Stores with per-record timeline consistency | Global user data with relaxed reads |

Points to state in an interview:

- CAP is a statement about one operation on one object during a partition. A single system can make different choices for different data: strong for the balance, eventual for the avatar.
- "CA" is not a choice for a distributed system, because partitions are not optional. A single-node database is CA only in the sense that it has no network to partition.
- Availability in CAP is stricter than an availability SLO. A CP system with fast failover can still offer 99.99 percent uptime.

Choose **consistency under partition** when:

- Two sides acting independently would violate an invariant that cannot be repaired afterwards.

Choose **availability under partition** when:

- Rejecting the request costs more than reconciling later, and a deterministic merge exists.

Choose **latency over consistency in normal operation** when:

- The read is on a user-facing hot path and slightly stale data is invisible or harmless.

---

## 10. Load balancing algorithms

| Algorithm | Decision input | Strength | Weakness | Fits |
|---|---|---|---|---|
| Round robin | Position in the server list | Trivial, no state | Ignores server capacity and request cost | Identical servers, uniform short requests |
| Weighted round robin | Static weights | Handles mixed instance sizes and canaries | Weights go stale when load shifts | Heterogeneous fleets, gradual rollouts |
| Least connections | Open connections per server | Adapts to long-lived or slow requests | Needs shared or per-balancer state. New servers get a burst | WebSocket gateways, variable request duration |
| Least response time | Observed latency, often with connection count | Routes around slow servers | Can oscillate. Fast-failing servers look attractive | Latency-sensitive services, with outlier ejection |
| Power of two choices | Pick two servers at random, send to the less loaded | Near-optimal balance with little state and no herd behaviour | Slightly worse than a global view | Large fleets with many independent balancers |
| Hash of client IP or key | Hash modulo server count | Sticky without a session table | Remaps most keys when the fleet changes. Skew behind NAT | Simple affinity needs |
| Consistent hashing | Position on a hash ring | Stable affinity when servers change | Uneven load unless virtual nodes or bounded-load variants are used | Cache nodes, stateful shards, sticky sessions |

Layer choice:

| Layer | Sees | Capabilities | Cost |
|---|---|---|---|
| L4 (transport) | IP addresses and ports | Very high throughput, protocol-agnostic, keeps TCP connections pinned | Cannot route by path, header or cookie |
| L7 (application) | Full HTTP or gRPC request | Path routing, retries, TLS termination, rate limiting, per-request balancing over HTTP/2 | More CPU per request, terminates the connection |

Choose **round robin or weighted round robin** when requests are short and uniform. Choose **least connections** for long-lived connections. Choose **power of two choices** when many balancers act independently and a shared view is impractical. Choose **consistent hashing** when the backend holds per-key state or a warm cache. Whatever the algorithm, add health checks, slow start for new instances and connection draining for removed ones.

---

## 11. ID generation

| Scheme | Size | Sortable by time | Coordination needed | Collision risk | Leaks information | Index locality |
|---|---|---|---|---|---|---|
| Database auto-increment | 64 bits | Yes, strictly on one node | A single writer or a ticket server | None | Row counts and growth rate | Excellent: appends to the right edge of the B-tree |
| UUID version 4 | 128 bits | No | None | Negligible: 122 random bits | Nothing | Poor: random inserts fragment B-tree indexes |
| Snowflake-style | 64 bits | Roughly, to the millisecond | Unique worker id per generator and a sane clock | None if worker ids are unique and the clock never moves backwards | Creation time and worker id | Good: mostly increasing |
| ULID or UUID version 7 | 128 bits | Yes, to the millisecond | None | Negligible within a millisecond | Creation time | Good: time-ordered prefix |

Reference layout of a Snowflake-style id: 1 unused sign bit, 41 bits of milliseconds since a custom epoch (about 69 years), 10 bits of worker id (1024 generators) and 12 bits of per-millisecond sequence (4096 ids per millisecond per generator). A ULID is 48 bits of millisecond timestamp followed by 80 random bits, written as 26 base32 characters that sort lexicographically.

Choose **auto-increment** when:

- One database owns the table, ids are not exposed publicly, and you want the smallest and most index-friendly key.

Choose **UUID version 4** when:

- Ids must be generated by clients or offline, must not reveal ordering, and the table is not dominated by primary-key index writes.

Choose **Snowflake-style** when:

- You need compact 64-bit ids that sort by time and are generated at high rate without a round trip, and you can assign worker ids and handle clock regression (refuse to generate until the clock catches up).

Choose **ULID or UUID version 7** when:

- You want time-ordered ids with no worker-id assignment and can afford 128 bits.

Do not use any time-ordered id as a secret. For public tokens such as short links, password-reset links or invite codes, use a random or encrypted identifier.

---

## 12. Client-server realtime transport

| Transport | Direction | Connection cost | Latency | Fits |
|---|---|---|---|---|
| Short polling | Client asks on a timer | A new request every interval, mostly empty | Up to the polling interval | Rarely changing status, simplest clients |
| Long polling | Server holds the request until data arrives or a timeout | One pending request per client, re-established after each message | Low | Fallback where persistent connections are blocked |
| Server-sent events | Server to client over one HTTP response | One long-lived connection | Low | Feeds, notifications, live dashboards |
| WebSocket | Bidirectional frames over one connection | One long-lived stateful connection. Needs sticky routing and a session registry | Lowest | Chat, collaborative editing, location streaming |

- Choose polling when updates are infrequent and a delay of seconds is fine.
- Choose server-sent events when only the server pushes and automatic reconnection with a last-event id is useful.
- Choose WebSocket when both sides send frequently. Budget for heartbeats, reconnection with resume tokens, and draining connections during deploys.

## How to use these in an interview

1. Name the two or three options that are actually plausible for the requirement.
2. State the property that decides it (invariant, access pattern, read-to-write ratio, latency budget, failure tolerance).
3. Pick one, say what you give up, and say what would make you change your mind. Worked examples are in the [case studies](README.md#case-studies).
