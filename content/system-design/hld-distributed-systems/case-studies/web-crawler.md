# Case Study: Web Crawler

> This is an interview-style reference design for a large-scale web crawler that feeds a search index. It is not a description of how any real company's system works. Every scale number below is an assumption chosen for the exercise.

Related reading: [trade-off matrices](../trade-off-matrices.md) for partitioning, message delivery semantics and storage families.

## 1. Problem statement and clarifying questions

Design a system that starts from a set of seed URLs, downloads web pages, extracts links, and keeps discovering and re-fetching pages so that a downstream indexer has a fresh copy of the web.

Questions to ask before designing:

- What is the purpose: search indexing, archiving, or training data? That decides freshness and coverage targets.
- How many pages, and how often should each be refreshed?
- HTML only, or images, PDFs and other formats too?
- Must JavaScript be executed to render pages?
- What are the politeness rules: robots.txt, crawl delay, maximum load per site?
- Is the crawl one-off or continuous?

## 2. Requirements

### Functional

- Fetch pages over HTTP and HTTPS starting from seeds, and follow extracted links.
- Obey robots.txt and a per-host rate limit.
- Avoid fetching the same URL repeatedly within a refresh cycle, and detect duplicate content.
- Store raw content and metadata for downstream consumers.
- Re-crawl pages on a schedule that depends on their importance and how often they change.

### Non-functional

- Throughput: 10 billion pages per month.
- Politeness: never exceed the allowed request rate for any host. This is a hard constraint, not a best effort.
- Robustness: malformed HTML, slow servers, redirect loops and crawler traps must not stall or crash the system.
- Scalability: add fetch capacity by adding machines.
- Durability of crawl state: a crash must not lose the frontier.

### Out of scope

- The search index and ranking, JavaScript rendering (noted as an extension), login-protected content, non-HTTP protocols.

## 3. Back-of-the-envelope estimation

All inputs are assumptions for this exercise, not real company figures.

| Input (assumed) | Value |
|---|---|
| Pages fetched per month | 10 billion |
| Average page size (HTML, uncompressed) | 100 KB |
| Compression ratio for stored HTML | 5 to 1 |
| Average fetch time (connect, wait, download) | 2 seconds |
| Maximum request rate per host | 1 request per second |
| Distinct URLs known to the system | 50 billion |
| Average URL length | 80 bytes |
| Average outgoing links per page | 50 |

Arithmetic:

- Fetch rate: 10,000,000,000 / (30 x 86,400 s) = 10^10 / 2,592,000 = about 3,860 pages per second on average. Design for about 8,000 at peak.
- Download bandwidth: 3,860 x 100 KB = 386 MB per second = about 3.1 Gbps.
- Raw content: 10^10 x 100 KB = 1 PB per month. Stored compressed: 200 TB per month.
- Concurrent connections: 3,860 fetches per second x 2 seconds each = about 7,700 open connections. One asynchronous fetcher process can hold thousands, so tens of fetcher machines are enough for input and output. Parsing CPU decides the rest.
- Politeness constraint: at 1 request per second per host, 3,860 pages per second needs at least 3,860 different hosts being fetched at every moment.
- Links extracted: 3,860 x 50 = about 193,000 URLs per second pass through the dedup check.
- URL set: 50,000,000,000 x 80 bytes = 4 TB of raw URLs. As 8-byte fingerprints: 400 GB. As a Bloom filter at 10 bits per URL: 500 gigabits = 62.5 GB, with roughly a 1 percent false-positive rate.

What the numbers say: raw fetching is not the bottleneck. The hard parts are the frontier, which must hand out the right URL at the right time from tens of billions while respecting per-host limits, and the 193,000 per second "have we seen this URL" check.

## 4. API design

The crawler is an internal pipeline, so its interfaces are RPCs between components plus a small control API.

```text
Frontier service
  rpc GetBatch(fetcher_id, max_urls)        -> [ { url, host, priority, lease_id, lease_expires_at } ]
  rpc Report(lease_id, outcome)             // outcome: status, fetched_at, content_hash, next_fetch_hint
  rpc AddUrls([ { url, source_url, depth, priority_hint } ])

Content store
  rpc Put(url, fetch_time, headers, body)   -> content_id
  rpc Get(content_id)

Control plane
  POST /v1/seeds            body: { urls[] }
  PUT  /v1/hosts/{host}     body: { max_rps, blocked, priority_boost }
  GET  /v1/stats            -> fetch rate, error rates, frontier size, per-host backlog
```

`GetBatch` hands out URLs under a lease. If a fetcher dies, its leases expire and the URLs become eligible again. A URL can therefore be fetched twice, which is harmless.

## 5. Data model and storage choice

| Data | Store | Key | Why |
|---|---|---|---|
| URL metadata (state, last fetch, content hash, change rate, priority) | Wide-column store | row key: reversed host plus path, for example `com.example.www/path` | 50 billion rows. The reversed host keeps a site's URLs contiguous for per-host scans |
| Frontier queues | Disk-backed queues partitioned by host hash, with in-memory heads | host | Too large for memory. Must survive restarts |
| Seen-URL set | Bloom filter in memory in front of the URL metadata table | URL fingerprint | 193,000 checks per second. The filter avoids most table reads |
| Content fingerprints | Key-value store | content hash or similarity hash | Duplicate and near-duplicate detection |
| Raw page content | Object storage, many pages packed into large compressed archive files | `content_id` | 200 TB per month, write-once, read in bulk by the indexer |
| robots.txt cache | Key-value store with TTL of about 24 hours | host | Consulted before every fetch |
| DNS cache | In-memory on fetchers plus a shared resolver cache | hostname | Avoids a lookup per fetch |
| Fetch events | Event stream | partition by host | Decouples fetching from parsing and indexing |

## 6. High-level architecture

```mermaid
flowchart LR
    Seeds["Seed URLs"] --> Frontier["URL frontier"]
    Frontier --> Fetchers["Fetcher pool"]
    Fetchers --> DNS["DNS resolver cache"]
    Fetchers --> Robots["robots.txt cache"]
    Fetchers --> Web["Web servers"]
    Fetchers --> ContentStore["Content store (object storage)"]
    Fetchers --> FetchEvents["Fetch event stream"]
    FetchEvents --> Parsers["Parser and link extractor pool"]
    Parsers --> ContentDedup["Content dedup (fingerprints)"]
    Parsers --> UrlFilter["URL normaliser and filter"]
    UrlFilter --> SeenSet["Seen-URL filter"]
    SeenSet --> UrlDB["URL metadata store"]
    SeenSet --> Frontier
    Scheduler["Re-crawl scheduler"] --> UrlDB
    Scheduler --> Frontier
    FetchEvents --> Indexer["Downstream indexer"]
```

## 7. Key flow: fetching one URL

```mermaid
sequenceDiagram
    participant F as Frontier
    participant W as Fetcher
    participant R as Robots cache
    participant H as Web host
    participant C as Content store
    participant P as Parser
    participant S as Seen-URL filter

    W->>F: GetBatch
    F-->>W: URLs whose hosts are due with leases
    W->>R: Rules for host
    alt robots.txt missing or expired in cache
        W->>H: GET robots.txt
        H-->>W: Rules
        W->>R: Cache rules with TTL
    end
    alt URL allowed
        W->>H: GET page with timeout and size cap
        H-->>W: Status and headers and body
        W->>C: Store body and headers
        W->>F: Report outcome and content hash
        W->>P: Fetch event with content id
        P->>P: Parse and extract and normalise links
        P->>S: Check each link
        S-->>P: New links only
        P->>F: AddUrls for new links
    else URL disallowed
        W->>F: Report skipped by robots
    end
```

## 8. Deep dives

### 8.1 The URL frontier: priority and politeness together

The frontier must satisfy two goals that pull against each other: fetch important pages first, and never hit one host faster than allowed. A single priority queue fails, because the top thousand URLs may all belong to one host. A plain FIFO per host has no notion of importance.

The classic two-level structure, described in published crawler literature such as the Mercator design, separates the two concerns:

| Stage | Structure | Purpose |
|---|---|---|
| Front queues | A small number of queues, for example 10, one per priority level | A prioritiser assigns each incoming URL a level from signals such as link-based importance, observed change rate and depth from a seed |
| Router | Draws from front queues with a bias toward high priority, and moves each URL to the back queue of its host | Mixes priorities without starving low ones |
| Back queues | One FIFO queue per host. Only one queue per host exists | Guarantees that at most one fetch per host is in flight |
| Ready heap | A min-heap of (earliest next fetch time, host) | A fetcher takes the host at the top if its time has come, takes one URL from that host's queue, and after the fetch the host is re-inserted with time = now + delay |

Politeness details:

- The delay per host is the maximum of the configured minimum, the `Crawl-delay` value if the host's robots.txt gives one, and an adaptive value such as a multiple of the last response time. Slow or erroring hosts are automatically visited less often.
- The limit applies per host and, more conservatively, per IP address, because many hostnames can share one server.
- HTTP 429 and 503 responses with `Retry-After` push the host's next fetch time out and increase its delay.

Scaling the frontier:

- Partition by hash of host across frontier nodes. All URLs of a host live on one node, so the "one in-flight fetch per host" rule needs no distributed lock. Consistent hashing limits movement when nodes are added.
- Keep only the head of each queue in memory. The bulk lives on disk in append-only segments. With 50 billion URLs this is necessary.
- Hosts with enormous backlogs get a per-host cap in the frontier. The surplus stays in the URL metadata store and is fed in gradually by the scheduler.
- Leases make hand-out at-least-once. A crashed fetcher's URLs reappear after the lease expires.

### 8.2 Deduplication: URLs and content

**URL normalisation** comes first, so that trivially different strings map to one key: lower-case the scheme and host, remove default ports and fragments, resolve relative paths and dot segments, sort query parameters, and drop known tracking parameters. Honour `rel="canonical"` hints after fetching.

**Seen-URL test** at 193,000 per second:

| Option | Memory for 50 billion URLs | False positives | Trade-off |
|---|---|---|---|
| Exact set of full URLs | About 4 TB | None | Must be on disk. One random read per check is too slow without a filter in front |
| Exact set of 8-byte fingerprints | About 400 GB | Negligible collisions | Fits a sharded in-memory store, at a cost |
| Bloom filter, 10 bits per URL | About 62.5 GB | About 1 percent | A false positive means a new URL is wrongly skipped. No false negatives |

Chosen: a Bloom filter partitioned by host hash, alongside the frontier partition, in front of the authoritative URL metadata table. "Definitely not seen" goes straight to the frontier. "Possibly seen" is confirmed against the table in batches for high-priority URLs. For low-priority URLs the 1 percent loss is accepted. Bloom filters do not support deletion, so the filter is rebuilt from the table periodically.

**Content dedup:** the same content often appears under many URLs (mirrors, session ids, printer-friendly versions).

- Exact duplicates: a strong hash of the body. If the hash exists, record the URL as an alias and skip storing and indexing again.
- Near duplicates: a similarity hash such as simhash over word shingles. Pages whose fingerprints differ in only a few bits are treated as the same document. This catches pages that differ only in a timestamp or an advertisement block.
- Conditional requests (`If-None-Match`, `If-Modified-Since`) let the server answer 304 Not Modified on a re-crawl, which saves bandwidth for unchanged pages.

### 8.3 Traps, robustness and freshness

Crawler traps and hostile inputs:

| Problem | Example | Defence |
|---|---|---|
| Infinite URL spaces | Calendars with a "next month" link forever, session ids in paths | Maximum depth from a seed, a per-host URL budget, pattern detection for repeating path segments |
| Redirect loops | A redirects to B, which redirects to A | Cap redirects at about 5 and track visited URLs within the chain |
| Huge or endless responses | Multi-gigabyte files, slow-drip responses | Size cap, total timeout, minimum transfer rate |
| Link farms and spam | Thousands of generated hosts linking to each other | Host and domain reputation, budget per registered domain and not only per hostname |
| Malformed HTML | Unclosed tags, wrong character sets | Tolerant parser, isolated worker processes with memory limits, a dead-letter queue for pages that crash the parser |
| Dynamic pages that need JavaScript | Content rendered on the client | A separate, much more expensive rendering pool used selectively. Out of scope here |

Freshness: a fixed monthly cycle wastes fetches on pages that never change and misses pages that change hourly. The scheduler keeps, per URL, an estimate of change frequency from past fetches (did the content hash change?) and sets the next fetch time accordingly, bounded by a minimum and a maximum interval and weighted by page importance. Sitemaps and feeds are polled as cheap change signals.

DNS: resolution can dominate fetch latency. Fetchers use a local caching resolver, respect record lifetimes within sane bounds, and resolve asynchronously in batches.

## 9. Bottlenecks, failure modes and mitigations

| Failure or bottleneck | Effect | Mitigation |
|---|---|---|
| Fetcher crash | In-flight URLs lost | Leases expire and URLs are re-issued. Fetching is idempotent |
| Frontier node crash | Its hosts stop being crawled | Disk-backed queues with replication or a write-ahead log. A standby takes over the partition |
| Seen-filter loss | Dedup lost for that partition | Rebuild from the URL metadata store. Meanwhile check the store directly at reduced throughput |
| Too few eligible hosts | Fetchers idle while the frontier is huge | Bias the router toward host diversity. Monitor the count of ready hosts |
| One huge site dominates | The frontier fills with one host | Per-host budget and queue cap |
| Slow hosts hold connections | Fetcher slots exhausted | Timeouts, per-host concurrency of one, adaptive delay |
| DNS resolver overload | Fetch latency rises | Caching, several resolvers, batching |
| Parser backlog | Link discovery lags | The fetch event stream buffers. Parsers scale on lag independently of fetchers |
| Accidental overload of a site | Complaints or blocking | Hard per-host and per-IP limits enforced in the frontier, a descriptive user agent with contact details, an operator kill switch per host |
| Duplicate fetches after a partition move | Wasted work | Accepted. At-least-once is cheaper than coordination |

## 10. Trade-offs and alternatives rejected

| Decision | Chosen | Alternative rejected | Reason |
|---|---|---|---|
| Frontier structure | Priority front queues plus per-host back queues and a time-ordered heap | One global priority queue | Cannot enforce per-host politeness without scanning past blocked entries |
| Frontier partitioning | By host hash | By URL hash | Keeps a host's queue and rate state on one node, with no distributed lock |
| Seen test | Bloom filter in front of the authoritative table | Exact lookup for every link | 193,000 lookups per second against 50 billion rows is too expensive. One percent false positives are acceptable for low-priority URLs |
| Traversal order | Priority-driven, roughly breadth-first | Depth-first | Depth-first dives into traps and hammers one host |
| Fetch and parse | Decoupled by an event stream | Parse inline in the fetcher | Fetching is input and output bound, parsing is CPU bound. They scale and fail separately |
| Delivery semantics | At-least-once with leases | Exactly-once hand-out | Duplicate fetches are harmless. Coordination would cost throughput |
| Content storage | Large packed archive files in object storage | One object or database row per page | Billions of tiny objects are costly to store and to scan in bulk |
| Re-crawl policy | Adaptive per-URL interval | Uniform cycle | Spends the fetch budget where content actually changes |
| Rendering | Raw HTML only by default | Headless browser for every page | Rendering costs orders of magnitude more CPU per page |

## 11. How the answer changes by level

| Level | Expected |
|---|---|
| Intermediate (SDE-2) | Describes the loop: frontier, fetch, parse, extract links, dedup, enqueue. Uses a queue and a visited set, mentions robots.txt and breadth-first order, and stores content in object storage. |
| Senior (SDE-3) | Designs the two-level frontier and explains why politeness shapes the whole system. Sizes the seen-set and chooses a Bloom filter with its false-positive consequence. Partitions by host, uses leases for fault tolerance, handles traps, redirects and timeouts, and separates fetchers from parsers. |
| Staff | Treats crawl budget as an optimisation problem: allocating fetches across importance and change rate, and measuring freshness and coverage. Discusses multi-region fetching close to target hosts, DNS and bandwidth cost, selective rendering, abuse and legal considerations of crawling, operational controls (per-site kill switches, complaint handling), and how downstream consumers get incremental, replayable output. |
