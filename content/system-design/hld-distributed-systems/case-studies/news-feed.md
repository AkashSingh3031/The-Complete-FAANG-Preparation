# Case Study: News Feed

> This is an interview-style reference design for the home feed of a social network. It is not a description of how any real company's system works. Every scale number below is an assumption chosen for the exercise.

Related reading: [trade-off matrices](../trade-off-matrices.md) for push versus pull, caching and wide-column storage.

## 1. Problem statement and clarifying questions

Design the service that shows a user a feed of recent posts from the accounts they follow, and lets users publish posts that appear in their followers' feeds.

Questions to ask before designing:

- Is the feed reverse-chronological or ranked by relevance?
- Is the relationship one-directional (follow) or mutual (friend)? What is the largest follower count?
- What do posts contain: text only, or media too?
- How quickly must a new post appear in followers' feeds?
- How far back can a user scroll?
- Are likes, comments and ads part of this design?

## 2. Requirements

### Functional

- Publish a post with text and optional media references.
- Fetch the home feed, paginated, newest or most relevant first.
- Follow and unfollow accounts.
- Deleted posts disappear from feeds.

### Non-functional

- Feed read latency under 200 ms at p99.
- A new post is visible to online followers within 5 seconds for ordinary accounts, and within 1 minute for accounts with millions of followers.
- Availability 99.99 percent for reads. Serving a slightly stale feed is better than an error.
- Eventual consistency is acceptable: followers may see a post at slightly different times.
- Read-heavy, with a heavy-tailed follower distribution.

### Out of scope

- The ranking model's features and training, ads insertion, media upload and transcoding (see [video streaming](youtube-video-streaming.md)), notifications (see [notification system](notification-system.md)), search.

## 3. Back-of-the-envelope estimation

All inputs are assumptions for this exercise, not real company figures.

| Input (assumed) | Value |
|---|---|
| Daily active users | 300 million |
| Feed fetches per user per day | 10 |
| Posts per day | 60 million |
| Average followers per author | 200 |
| Largest follower count | 100 million |
| Timeline entries kept per user | 500 |
| Size of one timeline entry (post id, author id, timestamp) | 24 bytes |
| Average post size (text plus metadata) | 1 KB |
| Peak-to-average ratio | 3 |

Arithmetic:

- Feed reads: 300,000,000 x 10 = 3 billion per day = about 34,700 per second on average, about 104,000 at peak.
- Post writes: 60,000,000 / 86,400 = about 694 per second on average, about 2,100 at peak.
- Read-to-write ratio: 3,000,000,000 / 60,000,000 = 50 to 1.
- Fan-out on write: 60,000,000 x 200 = 12 billion timeline inserts per day = about 139,000 per second on average.
- One post from the largest account: 100 million inserts. At 139,000 per second of total capacity this single post would take 100,000,000 / 139,000 = about 12 minutes of the whole system's write budget.
- Timeline cache: 300,000,000 users x 500 entries x 24 bytes = 3.6 TB of memory. At 64 GB usable per node = about 57 nodes, about 170 with three replicas.
- Post storage: 60,000,000 x 1 KB = 60 GB per day = about 22 TB per year.

What the numbers say: pre-computing timelines is affordable for the average author (200 inserts per post) and makes the 50-to-1 read path cheap. It is not viable for very large accounts. The design needs both strategies.

## 4. API design

```text
POST /v1/posts
  headers: Idempotency-Key
  body: { text, media_ids[] }
  201:  { post_id, created_at }

DELETE /v1/posts/{post_id}                       -> 204

GET /v1/feed?limit=20&cursor=<opaque>
  200: { items: [ { post_id, author, text, media, created_at, counts } ],
         next_cursor }

POST   /v1/users/{id}/follow                     -> 204
DELETE /v1/users/{id}/follow                     -> 204
```

The cursor encodes the position in the ordered list (score or timestamp, plus post id as a tie-breaker), not an offset. With offset pagination, new posts arriving at the top shift every item and cause duplicates or gaps while scrolling.

## 5. Data model and storage choice

| Data | Store | Key | Why |
|---|---|---|---|
| Posts | Wide-column or sharded relational store, plus a post cache | `post_id` (time-ordered 64-bit id) | Point reads by id, 22 TB per year, immutable content |
| Posts by author | Wide-column | partition `author_id`, clustering `post_id DESC` | "Recent posts by X" for the pull path and profile pages |
| Follow graph | Wide-column or sharded relational store, two tables | `followers(followee_id, follower_id)` and `following(follower_id, followee_id)` | Fan-out needs "who follows X". Feed read needs "whom does U follow" |
| Home timeline | In-memory store, sorted list or sorted set per user | `timeline:{user_id}` holding (score, post_id) | Precomputed, capped at 500, rebuilt on demand |
| Engagement counters | Key-value counters, write-behind to durable storage | `post_id` | Eventually consistent |
| Fan-out work | Event stream partitioned by `post_id` | Post-created events | Durable, replayable, absorbs bursts |

The timeline holds post ids only, not post bodies. Bodies are hydrated at read time from the post cache. This keeps timeline memory small and means an edited or deleted post needs no update in 200 timelines.

## 6. High-level architecture

```mermaid
flowchart LR
    Client["Client app"] --> Gateway["API gateway"]
    Gateway --> PostSvc["Post service"]
    Gateway --> FeedSvc["Feed service"]
    Gateway --> GraphSvc["Follow graph service"]
    PostSvc --> PostDB["Post store"]
    PostSvc --> PostEvents["Post event stream"]
    PostEvents --> FanoutWorkers["Fan-out workers"]
    FanoutWorkers --> GraphSvc
    GraphSvc --> GraphDB["Follow graph store"]
    FanoutWorkers --> Timelines["Timeline cache (per user)"]
    FeedSvc --> Timelines
    FeedSvc --> GraphSvc
    FeedSvc --> AuthorPosts["Recent posts of large accounts (cache)"]
    FeedSvc --> Ranker["Ranking service"]
    FeedSvc --> PostCache["Post and counter cache"]
    PostCache --> PostDB
```

## 7. Key flow: publish with hybrid fan-out, then read

```mermaid
sequenceDiagram
    participant A as Author
    participant P as Post service
    participant S as Post event stream
    participant W as Fan-out worker
    participant G as Graph service
    participant T as Timeline cache
    participant F as Feed service
    participant R as Reader

    A->>P: Create post
    P->>P: Persist post and assign post id
    P->>S: Append post created event
    P-->>A: 201 created
    S->>W: Deliver event
    W->>G: Follower count of author
    alt ordinary author
        W->>G: Page through active followers
        G-->>W: Follower id batches
        W->>T: Push post id to each follower timeline and trim
    else large account
        W->>T: Add post id to recent posts of this author only
    end
    R->>F: GET feed
    F->>T: Read precomputed timeline of reader
    F->>G: Large accounts the reader follows
    F->>T: Read recent posts of those accounts
    F->>F: Merge then rank then filter deleted and blocked
    F-->>R: Page of hydrated posts with cursor
```

## 8. Deep dives

### 8.1 Fan-out strategy: push, pull and the hybrid

| | Fan-out on write (push) | Fan-out on read (pull) |
|---|---|---|
| Work per post | One insert per follower | One insert |
| Work per feed read | One timeline read | One query per followee, then a merge |
| Read latency | Low and predictable | Grows with the number of followees |
| Wasted work | Timelines of users who never open the app | None |
| Large accounts | 100 million inserts per post | No extra cost |

Hybrid rules used here:

1. **Threshold on follower count.** Authors below a threshold, for example 100,000 followers, are pushed. Authors above it are pulled: their post is written only to a per-author "recent posts" list.
2. **Push only to active followers.** The fan-out worker skips followers who have not opened the app in, say, 14 days. Their timelines are rebuilt lazily on their next visit with the pull path. Given that only a fraction of registered users are active on any day, this removes a large share of the 12 billion daily inserts.
3. **Read-time merge.** The feed service reads the precomputed timeline and the recent-post lists of the large accounts the reader follows. That list is small for most users, and cached per user. It merges both by score.
4. **Timeline cap.** Each timeline is trimmed to 500 entries on insert. Scrolling past the cap falls back to the pull path for older content.

Fan-out execution details:

- The post service only appends an event. Publishing latency does not depend on follower count.
- Workers page through the follower list in batches of about 1,000 and write to timeline shards with pipelined commands. A post to 100,000 followers is 100 batches.
- Each batch is a separate task with its own checkpoint, so a worker crash resumes from the last completed batch instead of restarting. Inserting a post id into a sorted set is idempotent, so replays are harmless. That gives at-least-once delivery with an idempotent sink.
- Events are partitioned by `post_id`. Tasks of an author with 99,000 followers are spread across workers, so one author does not delay everyone else in a partition.
- An author crossing the threshold in either direction needs no migration: old posts remain where they were written, and timelines age out.

Follow and unfollow: on follow, backfill a few recent posts of the followee into the follower's timeline asynchronously. On unfollow, filter the author's posts at read time and let entries age out. Scanning a timeline to delete entries is not worth the cost.

### 8.2 Ranking and read-path assembly

A ranked feed is a two-stage pipeline. The timeline cache is the candidate source, not the final order.

1. **Candidate retrieval:** up to 500 post ids from the precomputed timeline, plus recent posts from followed large accounts. Target: under 20 ms.
2. **Filtering:** remove posts that were deleted, whose author the reader has blocked or muted, or that the reader has already seen (a per-user set or Bloom filter of seen post ids).
3. **Scoring:** a lightweight model scores each candidate from features such as recency, author affinity and engagement counts. Features come from a low-latency feature store. Scoring 500 candidates must fit in tens of milliseconds, so the heavy model work is precomputed offline and only a cheap function runs online.
4. **Hydration:** fetch post bodies, author profiles and counters for the top 20 through batched multi-get calls to caches.
5. **Pagination:** the ranked list for a session is cached briefly under a session key, so page 2 is consistent with page 1 instead of being re-ranked with different results.

Degradation ladder when dependencies are slow: skip the ranker and serve reverse-chronological order, then skip the large-account merge, then serve the last cached page. The feed should almost never return an error.

### 8.3 Consistency, deletes and cache loss

- **Deletes:** the post is marked deleted in the post store and evicted from the post cache. Timelines are not edited. Hydration drops ids whose post is missing or deleted. A reader may briefly get 19 items instead of 20. The feed service over-fetches candidates to compensate.
- **Edits:** timelines store ids only, so edits are visible on the next hydration.
- **Timeline loss:** the timeline cache is a derived view. If a node is lost and replicas are gone, a user's timeline is rebuilt on demand with the pull path: read `following`, fetch the latest posts per followee from "posts by author", merge and store. The pull path is therefore mandatory, and it is exercised continuously by returning inactive users.
- **Read-your-writes:** authors expect their own post at the top of their feed immediately. The client inserts it locally, and the feed service always merges the reader's own recent posts.
- **Ordering:** `post_id` is time-ordered, so ties and the reverse-chronological fallback need no extra sort key.

## 9. Bottlenecks, failure modes and mitigations

| Failure or bottleneck | Effect | Mitigation |
|---|---|---|
| Post from a very large account | Fan-out backlog delays everyone | Pull path above the threshold. Separate queue for large fan-outs so they cannot starve small ones |
| Fan-out worker lag | New posts appear late | Autoscale on stream lag. Prioritise active and online followers. Alert on the age of the oldest unprocessed event |
| Timeline cache node loss | Missing timelines | Replicas. Rebuild on demand with the pull path. Rate-limit rebuilds to protect the graph and post stores |
| Follow graph store slow | Fan-out and rebuild stall | Cache follower pages and each user's large-account list. The read path still serves existing timelines |
| Hot post (viral) hydration | Post cache hot key | In-process cache on feed servers for the hottest posts. Counters served approximately |
| Ranker timeout | Slow feeds | Strict time budget with fallback to chronological order |
| Thundering herd at a peak event | Read spike | Serve cached pages for a few seconds. Shed ranking first |
| Duplicate items across pages | Poor experience | Cursor pagination with a session-cached ranked list and a seen-set |
| Counter write load | Hot rows | In-memory increments flushed in batches (write-behind) |
| Region failure | Regional users affected | Post and graph stores replicated across regions. Timeline caches are regional and rebuilt after failover |

## 10. Trade-offs and alternatives rejected

| Decision | Chosen | Alternative rejected | Reason |
|---|---|---|---|
| Fan-out | Hybrid: push below a follower threshold, pull above it | Pure push | One post from the largest account would consume minutes of total write capacity |
| Fan-out | Hybrid | Pure pull | Feed reads outnumber posts 50 to 1. Per-read scatter-gather over hundreds of followees cannot meet 200 ms |
| Timeline contents | Post ids only | Full post bodies | Smaller memory. Deletes and edits need no fan-out |
| Timeline storage | In-memory, derived, capped at 500 | Durable per-user timeline table | It can be rebuilt from posts and the graph. Durability would add cost without adding correctness |
| Inactive users | No precomputation, rebuild on return | Push to everyone | Avoids most wasted writes |
| Fan-out trigger | Asynchronous via an event stream | Synchronous in the post request | Publishing latency must not depend on follower count. The stream gives retry and replay |
| Pagination | Opaque cursor | Offset and limit | The list changes between requests. Offsets produce duplicates and gaps |
| Consistency | Eventual | Strong ordering across followers | No user can observe the difference, and the cost would be very high |
| Unfollow | Filter at read time | Delete entries from the timeline | Avoids scanning. Entries age out |

## 11. How the answer changes by level

| Level | Expected |
|---|---|
| Intermediate (SDE-2) | Describes post, follow and feed APIs and tables. Explains fan-out on write and fan-out on read and their costs. Uses a cache for timelines and cursor pagination. |
| Senior (SDE-3) | Derives from the estimates why neither pure strategy works and designs the hybrid with a threshold and an active-user filter. Makes fan-out asynchronous, resumable and idempotent. Stores ids and hydrates at read time. Handles deletes, cache rebuild through the pull path, read-your-writes and a degradation ladder. |
| Staff | Frames the feed as candidate generation plus ranking and sets latency budgets per stage. Discusses multi-region timelines and consistency after failover, capacity planning for peak events, cost of memory versus recomputation, and tenant-like isolation of large fan-outs. Covers experimentation needs (running two rankers side by side), integrity filtering in the read path, and metrics that reflect user experience (time to first post visible, feed freshness, empty-feed rate). |
