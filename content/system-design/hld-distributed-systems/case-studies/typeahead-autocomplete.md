# Case Study: Typeahead and Search Autocomplete

> This is an interview-style reference design for the query suggestion feature of a search box. It is not a description of how any real company's system works. Every scale number below is an assumption chosen for the exercise.

Related reading: [trade-off matrices](../trade-off-matrices.md) for caching, partitioning and consistency models.

## 1. Problem statement and clarifying questions

Design the service that, as a user types into a search box, returns the most likely query completions for the text typed so far.

Questions to ask before designing:

- Are suggestions completions of the typed prefix only, or should they also correct spelling and match in the middle of a phrase?
- How many suggestions are shown, and how are they ranked: global popularity, recency, personal history?
- How fresh must they be? Should a query that started trending 10 minutes ago appear?
- Which languages and scripts must be supported?
- Must offensive or unsafe suggestions be filtered?
- What is the latency target as perceived by the user?

## 2. Requirements

### Functional

- Given a prefix, return the top 10 completions ranked by popularity.
- Suggestions reflect new trends within about 15 minutes, and long-term popularity through a daily rebuild.
- Blocked terms never appear, and removal takes effect within minutes.
- Support several languages. Matching is case-insensitive and tolerant of extra whitespace.

### Non-functional

- Latency: under 100 ms end to end at p99, which leaves about 20 ms for server processing. Slower suggestions arrive after the user has typed the next character and are useless.
- Availability 99.99 percent. If the service fails, the search box must still work without suggestions.
- Read-heavy by a very large factor. Suggestion data is updated in bulk, not per request.
- Eventual consistency: different servers may briefly hold different versions of the index.

### Out of scope

- Full search result ranking, spelling correction and fuzzy matching (discussed as an extension), personalised suggestions beyond a brief note, voice input.

## 3. Back-of-the-envelope estimation

All inputs are assumptions for this exercise, not real company figures.

| Input (assumed) | Value |
|---|---|
| Daily active users | 100 million |
| Searches per user per day | 10 |
| Suggestion requests per search after client debouncing | 6 |
| Peak-to-average ratio | 2 |
| Distinct queries kept in the index after frequency thresholding | 100 million |
| Average query length | 25 bytes |
| Suggestions stored per prefix | 10 |
| Maximum prefix length indexed | 20 characters |
| Size of one suggestion response | 500 bytes |

Arithmetic:

- Searches: 100,000,000 x 10 = 1 billion per day.
- Suggestion requests: 1,000,000,000 x 6 = 6 billion per day = 6 x 10^9 / 86,400 = about 69,400 per second on average, about 140,000 at peak.
- Raw query strings: 100,000,000 x 25 bytes = 2.5 GB.
- Distinct prefixes: each query contributes at most 20 prefixes, many shared. Assume an average of 5 new prefixes per query: 100,000,000 x 5 = 500 million prefix nodes.
- Index memory: each node stores 10 references to queries (10 x 4 bytes = 40 bytes) plus about 24 bytes of structure = 64 bytes. 500,000,000 x 64 bytes = 32 GB, plus 2.5 GB of strings = about 35 GB per full replica.
- Search log volume for the aggregation pipeline: 1,000,000,000 x 100 bytes = 100 GB per day.
- Egress: 140,000 x 500 bytes = 70 MB per second at peak.

What the numbers say: the whole index fits in the memory of one large machine or a few shards, so each request can be answered from local memory with no database call. The challenge is 140,000 requests per second with a 20 ms server budget, and updating a 35 GB structure without pausing reads.

## 4. API design

```text
GET /v1/suggest?q=<prefix>&lang=en&limit=10
  200: {
    prefix: "how to t",
    suggestions: [ { text: "how to tie a tie", score: 0.93 }, ... ],
    version: "2026-12-01T10:15Z"
  }
  headers: Cache-Control: public, max-age=300

Internal
  rpc Lookup(prefix, lang, limit)      -> suggestions          // served by index nodes
  rpc LoadIndex(version, shard)        -> ack                  // control plane tells nodes to load a new build
  PUT /v1/blocklist/{term}             -> 204                  // trust and safety tooling
```

The request is a cacheable `GET` with the prefix in the query string, so that browsers, CDNs and proxies can cache popular prefixes. No user identifier is part of the cache key for the global, non-personalised response.

## 5. Data model and storage choice

| Data | Store | Why |
|---|---|---|
| Serving index: prefix to top 10 completions | In-memory trie, or a sorted prefix table, on every index node, loaded from immutable index files | Lookup is O(length of prefix) with no input or output on the request path |
| Index build artefacts | Immutable versioned files in object storage | Atomic rollout and rollback by version |
| Raw search logs | Event stream, then object storage | Source for aggregation, about 100 GB per day |
| Query frequency table | Batch-processing output: (language, query, weighted count) | Input to the index build |
| Trending deltas | Small in-memory overlay, refreshed every few minutes | Freshness between full builds |
| Blocklist | Small replicated key-value set, held in memory on every node | Applied at build time and again at serve time |

Trie node layout:

```text
node {
  children:  map from character to child node (array or sorted list)
  top_k:     up to 10 (query_id, score) pairs, precomputed
}
query_table: query_id -> text
```

Storing the precomputed top 10 at every node is the central design decision. Without it, answering "top completions for prefix p" means visiting the whole subtree under p. For a one-letter prefix that is millions of nodes.

## 6. High-level architecture

```mermaid
flowchart LR
    User["Browser or app (debounce and local cache)"] --> CDN["CDN and edge cache"]
    CDN --> LB["Load balancer"]
    LB --> Suggest["Suggest service (stateless front)"]
    Suggest --> IndexNodes["Index nodes (in-memory trie shards)"]
    Suggest --> Blocklist["Blocklist (in memory)"]
    SearchSvc["Search service"] --> Logs["Search log stream"]
    Logs --> Batch["Daily batch aggregation"]
    Logs --> Streaming["Streaming trend detector"]
    Batch --> Builder["Index builder"]
    Builder --> Artifacts["Versioned index files (object storage)"]
    Artifacts --> IndexNodes
    Streaming --> Overlay["Trending overlay"]
    Overlay --> IndexNodes
    Admin["Trust and safety tools"] --> Blocklist
    Admin --> Builder
```

There are two independent paths. The serving path is read-only and memory-bound. The build path is offline and produces new immutable index versions.

## 7. Key flow: a keystroke

```mermaid
sequenceDiagram
    participant U as Client
    participant E as Edge cache
    participant S as Suggest service
    participant I as Index node
    participant B as Blocklist

    U->>U: User types a character then debounce 100 ms
    U->>U: Check local cache for prefix
    U->>E: GET suggest with prefix
    alt edge cache hit
        E-->>U: Cached suggestions
    else edge cache miss
        E->>S: Forward request
        S->>S: Normalise prefix and pick shard
        S->>I: Lookup prefix
        I->>I: Walk trie then merge top k with trending overlay
        I-->>S: Top 10 candidates
        S->>B: Filter blocked terms
        S-->>E: Suggestions with cache lifetime
        E-->>U: Suggestions
    end
    U->>U: Discard response if the input has changed since the request
```

## 8. Deep dives

### 8.1 Index structure and lookup

| Option | Lookup | Memory | Update | Notes |
|---|---|---|---|---|
| Trie with top-k at each node | O(L) node hops for a prefix of length L, then read a list | Highest: about 35 GB here | Rebuild offline. An in-place update of top-k touches up to L ancestors | Chosen for the serving path |
| Compressed trie (radix tree) | Same, fewer hops | Lower: chains of single children collapse into one node | Same | A practical refinement of the above |
| Sorted array of queries plus binary search | O(log N) to find the prefix range, then top-k needs a range-maximum structure or a scan | Lowest | Rebuild | Good when memory is tight. A range scan for short prefixes is too slow without extra indexing |
| Prefix to top-k key-value table | One hash lookup | Similar to a trie, with repeated prefix strings | Each prefix is independently writable | Simple to shard and to hold in a distributed cache. A good answer when a remote store is acceptable |
| Search-engine completion index | Purpose-built finite-state structure | Compact | Segment-based | Reasonable when a search cluster already exists |

Lookup steps on an index node:

1. Normalise the prefix: Unicode normalisation, lower-casing, collapsing whitespace. The same normalisation is applied to queries at build time.
2. Walk the trie one character at a time. If a character is missing there are no completions, so return an empty list.
3. Read the node's precomputed top-k list.
4. Merge with the trending overlay for that prefix, a small map, and re-sort.
5. Resolve query ids to text and return.

Total work is a handful of memory reads. The 20 ms budget is dominated by network and serialisation, not by the lookup.

Prefixes longer than 20 characters are not stored. The service returns the cached result of the 20-character prefix filtered by the full input, or nothing. Long prefixes are rare and nearly unique, so their value is low.

Sharding: one 35 GB replica fits on a large-memory machine, so the simplest layout is "every index node holds the full index" with the load balancer spreading requests. That gives the best availability, since any node can answer anything. If the index outgrows a machine, shard by language first and then by prefix range. Ranges should be chosen from the measured distribution, because a naive split by first letter is badly skewed.

### 8.2 Building and updating the index

Updating the trie on every search is rejected. It would turn a read-only structure into a contended one, popularity changes slowly for almost all queries, and a per-request write path at 12,000 searches per second across replicas buys nothing.

**Daily batch build:**

1. Aggregate search logs into (language, normalised query, count) over a window such as the last 30 days, with exponential time decay so that recent searches weigh more.
2. Filter: drop queries below a frequency threshold, which also protects privacy by removing rare and possibly personal queries. Drop blocklisted and policy-violating queries. Remove likely bot traffic.
3. Build the trie bottom-up. A node's top-k is the k-way merge of its children's top-k lists plus the query ending at the node itself, so one post-order pass computes all lists.
4. Serialise to an immutable versioned file per shard and upload it.
5. Roll out gradually: a node downloads the new version, loads it into memory beside the old one, validates it with a checksum and sample queries, and then atomically switches a pointer. Readers never block. The old version is kept for instant rollback. This needs memory headroom for two versions during the swap, or a rollout that takes nodes out of rotation one at a time.

**Trending overlay, every few minutes:**

- A streaming job counts queries in sliding windows and detects queries whose rate is far above their historical baseline.
- It publishes a small delta set of (prefix, query, boosted score) entries that index nodes hold in a separate map and merge at lookup time.
- Counting can be approximate, using sampling or a count-min sketch with a heavy-hitters list, because only the top of the distribution matters.
- The overlay passes through the same blocklist. Fast-moving trends are where abuse and sensitive events show up first.

**Removals** must be faster than a rebuild. The serve-time blocklist filter gives removal within minutes. The next build removes the term from the index itself. Because filtering can leave fewer than 10 results, nodes store a few extra candidates per prefix, for example 15.

### 8.3 Reducing requests: client and edge

A large share of the load can be removed before it reaches the service.

- **Debounce:** the client waits about 100 ms after the last keystroke before sending. Fast typists generate far fewer requests.
- **Client cache:** results for prefixes typed in this session are kept, so backspacing costs nothing.
- **Local narrowing:** if the response for "how t" contained fewer than 10 results, the client has every completion for that prefix, and "how to" can be answered locally by filtering.
- **Out-of-order responses:** each request carries a sequence number, or the client compares the response's prefix with the current input, and stale responses are discarded.
- **Edge caching:** the distribution of prefixes is heavily skewed. One and two-character prefixes are a small set with enormous volume. With `Cache-Control: public, max-age=300`, a CDN serves them without reaching the origin. The 5-minute lifetime bounds staleness. The index version in the response helps debugging.
- **Connection reuse:** HTTP/2 or HTTP/3 keep-alive avoids a handshake per keystroke.

Personalisation, if required, changes this picture: responses become per-user and uncacheable at the edge. A common compromise fetches the global list from the cache and blends in a small set of the user's own recent queries on the client or in a separate lightweight call.

## 9. Bottlenecks, failure modes and mitigations

| Failure or bottleneck | Effect | Mitigation |
|---|---|---|
| Index node crash | Lost capacity | Nodes are identical replicas. The load balancer removes the node. A replacement loads the index file from object storage |
| Slow cold start (loading 35 GB) | Reduced capacity after deploys | Memory-mappable index format, rolling restarts, capacity headroom |
| Bad index build (empty or corrupted) | Wrong or missing suggestions everywhere | Validation gates comparing size and sample queries against the previous build, canary rollout, instant rollback to the previous version |
| Offensive suggestion goes live | User harm | Serve-time blocklist with propagation within minutes, an operator tool to remove a term at once, review of trending entries |
| Traffic spike | Latency rises | Edge cache absorbs short prefixes. Autoscale. Shed load by returning empty suggestions, because the search box still works |
| Batch pipeline failure | Stale suggestions | Keep serving the last good build. Alert on the age of the build |
| Manipulation by bots | Spam completions promoted | Deduplicate by user or IP in aggregation, frequency thresholds, anomaly detection |
| Memory growth | Index no longer fits | Raise the frequency threshold, compress the trie, shard by language |
| Tail latency from garbage collection pauses | Missed latency budget | Off-heap or memory-mapped index, or hedged requests to a second replica after a short delay |
| Skewed shard load | One shard overloaded | Choose shard boundaries from the measured prefix distribution. Replicate hot shards more |

## 10. Trade-offs and alternatives rejected

| Decision | Chosen | Alternative rejected | Reason |
|---|---|---|---|
| Top-k computation | Precomputed at each node at build time | Subtree traversal at query time | Short prefixes have huge subtrees. Query-time traversal cannot meet 20 ms |
| Update model | Immutable daily build plus a small trending overlay | Update counts in real time on every search | Keeps the serving path read-only and lock-free. Popularity moves slowly except for trends, which the overlay covers |
| Index location | In process memory on index nodes | Remote database or cache lookup per request | Removes a network hop and its tail latency |
| Replication layout | Full index on every node | Shard by prefix from the start | 35 GB fits on one machine. Full replicas maximise availability and simplify routing |
| Freshness | Eventual: 5-minute edge cache, 15-minute trends | Strongly consistent suggestions | Nobody can observe the difference, and caching removes most load |
| Matching | Exact prefix | Fuzzy and infix matching | Much larger index and slower lookup. Left as an extension through a separate candidate source |
| Ranking | Global popularity with time decay | Fully personalised ranking | Personalised responses defeat edge caching. Blend on the client if needed |
| Rare queries | Dropped below a threshold | Index everything | Privacy and memory. Rare completions have little value |
| Failure behaviour | Fail silent, with no suggestions | Retry aggressively | Suggestions are an enhancement. Retries would amplify overload |

## 11. How the answer changes by level

| Level | Expected |
|---|---|
| Intermediate (SDE-2) | Proposes a trie and explains prefix lookup. Recognises that the top results must be stored or computed efficiently. Separates the query service from data collection and adds a cache. |
| Senior (SDE-3) | Stores precomputed top-k per node and explains why. Estimates index memory and decides between full replicas and sharding. Designs an offline build with atomic versioned rollout, plus a trending path. Uses debouncing, client caching and the edge cache to cut load, and handles out-of-order responses and blocklist removal. |
| Staff | Quantifies the latency budget across client, network, edge and server. Designs build validation, canarying and rollback as a data-deployment pipeline. Addresses multi-language tokenisation, abuse and manipulation resistance, privacy thresholds, and the cacheability cost of personalisation. Defines success metrics such as suggestion acceptance rate and keystrokes saved, and explains how to run experiments on ranking without fragmenting the cache. |
