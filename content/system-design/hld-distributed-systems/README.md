# High-Level Design (HLD) and Distributed Systems

Reference material for the system design round: a set of decision matrices for the choices that recur in every design, and ten worked case studies that apply them end to end.

Everything here is written as an interview-style reference design. The case studies are named after familiar products so the problem is easy to picture, but they do not describe how any real company's system works, and every scale number in them is an assumption chosen for the exercise.

Back to the [System Design overview](../README.md). For class-level design see [Low-Level Design and Machine Coding](../lld-machine-coding/README.md).

## How HLD rounds are scored by level

The same question is asked at every level. What changes is how much of the problem the candidate is expected to drive and how deep the reasoning goes.

| Dimension | Intermediate (SDE-2) | Senior (SDE-3) | Staff |
|---|---|---|---|
| Requirements | Lists functional requirements, asks a few clarifying questions | Separates functional from non-functional, states what is out of scope, pins down the one or two invariants that must never break | Challenges the brief, identifies the business constraint behind each requirement, and sets measurable SLOs |
| Estimation | Computes requests per second and storage with some prompting | Uses the numbers to rule designs in or out ("this fits in memory", "this needs a CDN") | Uses the numbers for cost, capacity headroom and growth, and knows which estimate the design is most sensitive to |
| Core design | A working design with standard components: load balancer, services, database, cache, queue | Each component is justified by an access pattern or a failure mode. Chooses storage and partition keys with reasons | Structures the system into independently operable parts with clear ownership, blast radius and evolution path |
| Deep dive | Explains one component correctly when asked | Finds the hard part unprompted and resolves it in detail: races, ordering, idempotency, hot keys | Compares several viable approaches, quantifies the difference, and knows where each breaks |
| Failure handling | Mentions replication and retries | Walks through specific failures and what the user sees. Designs retries to be safe | Designs degradation order, regional isolation, recovery objectives and safe rollout |
| Trade-offs | States a trade-off when asked | Volunteers what was given up and what would change the decision | Connects trade-offs to cost, team structure, operations and product direction |
| Communication | Follows the interviewer's lead | Drives the session with a clear structure and manages time | Leads like a design review: sets the agenda, invites challenge, and decides under uncertainty |

A rough reading of outcomes: a design that works on the happy path is the SDE-2 bar. Correct behaviour under concurrency and failure is the senior bar. A design that can be operated, evolved and paid for over several years is the staff bar. Each case study ends with a "how the answer changes by level" table that makes this concrete for that problem.

## Recommended reading order

1. **[Trade-off matrices](trade-off-matrices.md)** first. Skim all of it once, then return to individual tables while reading the case studies.
2. **Foundations (start here if HLD is new to you):** [URL shortener](case-studies/url-shortener.md), then [distributed rate limiter](case-studies/distributed-rate-limiter.md). Both are small enough to hold in your head and cover ID generation, caching, key-value storage and atomic counters.
3. **Read-heavy fan-out and caching:** [news feed](case-studies/news-feed.md), then [typeahead autocomplete](case-studies/typeahead-autocomplete.md).
4. **Asynchronous pipelines and delivery guarantees:** [notification system](case-studies/notification-system.md), then [web crawler](case-studies/web-crawler.md).
5. **Realtime and stateful connections:** [chat messaging](case-studies/whatsapp-messaging.md), then [ride hailing](case-studies/uber-ride-hailing.md).
6. **Large media and correctness-critical systems:** [video streaming](case-studies/youtube-video-streaming.md), then [payment ledger](case-studies/payment-ledger.md).

Suggested pace by level:

| Level | Focus |
|---|---|
| Intermediate (1-3 YOE) | Steps 1 to 3 in full. For the rest, read sections 1 to 7 of each case study and skim the deep dives |
| Senior (3-6 YOE) | Everything, with most time on the deep dives and the failure tables. Practise re-deriving each estimate without looking |
| Staff (6+ YOE) | Use the case studies as prompts. For each one, write your own alternatives table first, then compare, and extend the design to multi-region and to a tenfold growth in load |

## Case studies

| Case study | Core problem | Key trade-off |
|---|---|---|
| [URL shortener](case-studies/url-shortener.md) | Unique, non-guessable short codes and a very fast read path | Leased counter ranges with scrambling versus hashing or random codes. 302 for analytics versus 301 for fewer requests |
| [Distributed rate limiter](case-studies/distributed-rate-limiter.md) | Enforcing a shared limit across many gateway nodes within a 1 ms budget | Exactness versus latency: atomic server-side script per request versus leased local tokens. Fail open versus fail closed |
| [News feed](case-studies/news-feed.md) | Serving a personalised timeline when follower counts are heavy-tailed | Fan-out on write versus fan-out on read, resolved with a hybrid |
| [Typeahead autocomplete](case-studies/typeahead-autocomplete.md) | Top-k completions for a prefix in about 20 ms of server time | Precomputed immutable index with a trending overlay versus real-time updates. Cacheability versus personalisation |
| [Notification system](case-studies/notification-system.md) | Reliable multi-channel delivery through unreliable third-party providers | At-least-once with layered deduplication. Possible duplicate versus possible miss, chosen per category |
| [Web crawler](case-studies/web-crawler.md) | Fetching billions of pages while never overloading any single host | Throughput versus politeness. Approximate deduplication with a Bloom filter versus exact lookup |
| [Chat messaging (like WhatsApp)](case-studies/whatsapp-messaging.md) | Ordered, durable message delivery to devices that are often offline | Store until delivered versus keep history on the server. Single writer per conversation versus client timestamps |
| [Ride hailing (like Uber)](case-studies/uber-ride-hailing.md) | Matching riders to nearby drivers over a location index updated hundreds of thousands of times per second | Lossy in-memory geo index for candidates versus a strongly consistent store for assignment |
| [Video streaming (like YouTube)](case-studies/youtube-video-streaming.md) | Ingesting and transcoding large uploads, and delivering terabits per second of playback | Eager transcoding and storage cost versus playback quality. CDN cost versus origin load |
| [Payment ledger](case-studies/payment-ledger.md) | Moving money exactly once with an auditable, always-balanced record | Strong consistency and synchronous replication over latency. Local transactions with transit accounts versus two-phase commit |

## Structure of every case study

Each file follows the same eleven sections, in the order you would present them in an interview:

1. Problem statement and clarifying questions
2. Functional and non-functional requirements, with explicit out-of-scope items
3. Back-of-the-envelope estimation with the arithmetic shown
4. API design
5. Data model and storage choice
6. High-level architecture diagram
7. Sequence diagram of the most important flow
8. Deep dives on the two or three hardest parts
9. Bottlenecks, failure modes and mitigations
10. Trade-offs made and alternatives rejected
11. How the answer changes by level

## Which matrix each case study exercises

| Topic in the [trade-off matrices](trade-off-matrices.md) | Case studies that apply it |
|---|---|
| SQL versus NoSQL families | Payment ledger (relational), chat messaging (wide-column), URL shortener (key-value) |
| Consistency models | Payment ledger (strong), ride hailing (strong for assignment, eventual for location), news feed (eventual) |
| Replication | Payment ledger (synchronous single-leader), chat messaging (quorum writes) |
| Partitioning | Ride hailing (by region), web crawler (by host), rate limiter (consistent hashing) |
| Caching | URL shortener (multi-tier cache-aside), news feed (derived timeline cache), video streaming (CDN tiers) |
| Sync versus async communication | Notification system, video streaming (transcode pipeline), news feed (fan-out stream) |
| Delivery semantics | Chat messaging, notification system, payment ledger (idempotency keys) |
| Push versus pull | News feed, chat messaging (group fan-out) |
| CAP and PACELC | Payment ledger (consistency first), rate limiter (availability first) |
| Load balancing | Chat messaging (stateful gateways), typeahead (identical replicas) |
| ID generation | URL shortener, chat messaging (time-ordered message ids) |

## How to practise with this material

- Set a 45-minute timer and answer the problem on paper before opening the case study. Compare section by section.
- Redo the estimation with different assumptions (ten times the users, half the read ratio) and note which design decisions flip.
- For every "alternatives rejected" row, state the condition under which the rejected option becomes the right one.
- Explain the sequence diagram aloud without notes. If a step is hard to explain, that step is where an interviewer will probe.
