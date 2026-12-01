# Problem bank

Offer two problems that fit the track and level. "Core difficulty" is what the deep dive should reach.

## LLD / machine coding

| Problem | Level | Core difficulty | Extension to ask for |
|---|---|---|---|
| LRU cache | beginner-intermediate | O(1) get and put with a hash map and doubly linked list | Thread safety; time-based expiry |
| Parking lot | intermediate | Entity modelling; pluggable spot allocation | A new vehicle size; a pricing rule |
| Rate limiter | intermediate | Several algorithms behind one interface; injectable clock | Per-key limits; a distributed version |
| Splitwise | intermediate | Split validation; exact money arithmetic; debt simplification | Multiple currencies; groups |
| Elevator | intermediate-experienced | State machine; dispatch strategy | Peak-hour strategy; maintenance mode |

## HLD / distributed systems

| Problem | Level | Core difficulty |
|---|---|---|
| URL shortener | intermediate | Unique code generation; read-heavy caching |
| Distributed rate limiter | intermediate-senior | Atomic counters across nodes; accuracy versus latency |
| News feed | senior | Fan-out on write versus read; ranking |
| Notification system | senior | Queues, retries, deduplication, user preferences |
| Typeahead / autocomplete | senior | Low-latency prefix lookup; keeping suggestions fresh |
| Messaging (WhatsApp-like) | senior | Ordering, delivery receipts, offline delivery |
| Ride hailing (Uber-like) | senior | Geospatial indexing; matching; location update volume |
| Video streaming (YouTube-like) | senior-staff | Upload and transcoding pipeline; adaptive bitrate; CDN |
| Payment ledger | senior-staff | Idempotency; double-entry invariants; reconciliation |
| Web crawler | senior-staff | Politeness; deduplication; frontier prioritisation |

## AI / LLM system design

| Problem | Level | Core difficulty |
|---|---|---|
| Question answering over company documents (RAG) | senior | Chunking, retrieval quality, citations, access control, freshness |
| Search that mixes keyword and semantic matching | senior | Fusion, reranking, filtering, index choice |
| LLM inference service for many tenants | senior-staff | Batching, time to first token, caching, routing, cost |
| Coding agent that executes commands | staff | Sandboxing, least privilege, approval, prompt injection |
| Evaluation and guardrail pipeline for an LLM product | senior-staff | Offline and online metrics, regression gates, judge calibration |

If the source repository is available, each of these has a reference design under `content/system-design/` (`lld-machine-coding/`, `hld-distributed-systems/case-studies/`, `ai-llm-system-design/`).
