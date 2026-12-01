# Hybrid Search (Lexical + Dense Retrieval)

Hybrid search runs a keyword retriever and an embedding retriever side by side and merges their
results. It is the retrieval layer underneath most production RAG systems, semantic product
search and document search, because each retriever covers the other's blind spots.

**Typical interview prompt:** "Design semantic search over 100 million documents" or "Our
vector search misses exact part numbers. How would you fix retrieval?"

## 1. Problem framing and clarifying questions

| Question | Why it matters |
|---|---|
| How many documents or chunks, and how fast does the corpus grow? | Drives index family, memory and sharding |
| What do queries look like: keywords, identifiers, natural-language questions? | Identifier-heavy queries need lexical; paraphrases need dense |
| What latency and queries-per-second targets apply? | Decides how many candidates you can afford to rerank |
| What recall is required? Is missing a relevant result costly? | Sets ANN parameters and whether exact search is needed |
| Which filters are applied (tenant, permissions, date, category)? | Selective filters break naive ANN search |
| How often are documents updated or deleted? | Some index types handle updates poorly |
| Is the corpus multilingual or domain-specific? | Affects tokenisation, analyzers and embedding model choice |
| What is the memory and hardware budget? | Decides whether vectors must be compressed |

## 2. Requirements

### Functional

- Return the top-k most relevant items for a free-text query.
- Support structured filters and per-user access filters.
- Support near-real-time inserts, updates and deletes.
- Return scores and enough debug information to explain a ranking.

### Non-functional

- Low tail latency for the retrieval stage (tens of milliseconds is a common target for
  first-stage retrieval, agreed per system).
- High recall in the candidate set, measured against exact search on a sample.
- Horizontal scalability through sharding and replication.
- Index builds and upgrades without downtime.

## 3. Lexical retrieval (BM25)

Lexical retrieval matches the query's terms against an **inverted index** (term to list of
documents containing it). BM25 is the standard scoring function.

```text
score(D, Q) = sum over query terms q of:
    IDF(q) * ( f(q, D) * (k1 + 1) ) / ( f(q, D) + k1 * (1 - b + b * |D| / avgdl) )
```

- `f(q, D)` is the frequency of term `q` in document `D`.
- `IDF(q)` is higher for rare terms, so "kubernetes" outweighs "the".
- `k1` controls term-frequency saturation (commonly between 1.2 and 2.0): the tenth occurrence
  of a word adds much less than the first.
- `b` controls length normalisation (commonly 0.75): long documents are not rewarded just for
  being long.

**Strengths:** exact terms, identifiers, error codes, names, rare words; cheap; explainable;
no model to host. **Weakness:** vocabulary mismatch. A query for "laptop will not turn on" does
not match a document titled "notebook fails to boot".

## 4. Dense retrieval

Dense retrieval encodes query and document into vectors with an embedding model (a
**bi-encoder**: each side is encoded independently) and ranks by cosine similarity or dot
product. Documents are embedded offline; only the query is embedded at request time.

**Strengths:** paraphrases, synonyms, cross-lingual matching, questions phrased differently
from the answer. **Weaknesses:** weak on exact identifiers and rare tokens it has never seen,
weaker outside its training domain, opaque scores, and it needs approximate nearest-neighbour
(ANN) indexes to be fast.

### Why each fails alone

| Query | Lexical only | Dense only |
|---|---|---|
| `ERR_CONN_4031` | Finds the exact code | Often returns generic "connection error" pages |
| "how do I get my money back" | Misses the page titled "Refund policy" | Finds it |
| "SKU 88-2231-B specs" | Exact match | May confuse with similar SKUs |
| "something to keep coffee hot on a hike" | Matches scattered words poorly | Finds insulated flasks |
| A rare product or person name | Exact match | Unreliable if the name was unseen in training |
| Misspelled query | Fails unless fuzzy matching is configured | Often robust |

Neither column is uniformly better, which is the argument for hybrid.

## 5. Hybrid architecture

```mermaid
flowchart LR
    Query["User query"] --> Analyzer["Tokeniser and analyzer"]
    Query --> QueryEncoder["Query embedding model"]
    Analyzer --> Lexical["Inverted index BM25"]
    QueryEncoder --> Ann["ANN vector index"]
    Filters["Metadata and ACL filters"] --> Lexical
    Filters --> Ann
    Lexical --> Fusion["Rank fusion"]
    Ann --> Fusion
    Fusion --> Rerank["Cross-encoder reranker"]
    Rerank --> Results["Top k results"]
```

The two retrievers run in parallel, so hybrid latency is the slower of the two plus fusion,
not the sum.

## 6. Fusion

### 6.1 Reciprocal Rank Fusion (RRF)

RRF uses only the **rank** of each document in each list, never the raw score:

```text
RRF_score(d) = sum over retrievers r of  1 / (k + rank_r(d))
```

`rank_r(d)` is the 1-based position of document `d` in retriever `r`'s list (the term is
omitted if `d` is absent from that list). `k` is a smoothing constant; 60 is the value from the
original RRF paper and a common default.

Worked example with `k = 60`:

| Document | BM25 rank | Dense rank | RRF score |
|---|---|---|---|
| A | 1 | 3 | 1/61 + 1/63 = 0.03227 |
| B | 2 | 1 | 1/62 + 1/61 = 0.03252 |
| C | 3 | absent | 1/63 = 0.01587 |
| D | absent | 2 | 1/62 = 0.01613 |

Final order: B, A, D, C. Documents that both retrievers agree on rise to the top.

### 6.2 Weighted score fusion and the normalisation problem

The alternative combines scores directly:

```text
score(d) = alpha * norm(dense_score(d)) + (1 - alpha) * norm(bm25_score(d))
```

The difficulty is `norm`. BM25 scores are unbounded and depend on query length and corpus
statistics; cosine similarities sit in a narrow band. Min-max normalisation over each result
list is sensitive to a single outlier and makes scores incomparable across queries; z-score
normalisation assumes a distribution the scores may not follow.

| Method | Uses | Pros | Cons |
|---|---|---|---|
| RRF | Ranks only | No normalisation, robust, almost no tuning | Ignores score magnitude; a confident top hit counts the same as a marginal one |
| Weighted sum with min-max | Scores | Tunable `alpha`; uses score gaps | Outlier-sensitive; `alpha` needs labelled data |
| Weighted sum with z-score | Scores | Less outlier-sensitive than min-max | Distribution assumptions; still per-query |
| Learned fusion (learning to rank) | Scores plus other features | Best quality with enough labelled data | Needs training data and a model to maintain |

A sound default: start with RRF, move to weighted or learned fusion only when an evaluation set
shows a gain. Query-dependent weighting (favour lexical when the query looks like an
identifier) is a useful middle step.

## 7. ANN index families

Exact nearest-neighbour search compares the query with every vector, which is linear in corpus
size. ANN indexes trade a little recall for a large speed-up.

- **HNSW (Hierarchical Navigable Small World):** a multi-layer proximity graph. Search starts
  in a sparse top layer and greedily descends to denser layers. Key parameters: `M` (links per
  node), `efConstruction` (build-time search width) and `efSearch` (query-time search width).
- **IVF (Inverted File):** k-means clusters the vectors into `nlist` cells; a query scans only
  the `nprobe` nearest cells.
- **Product Quantisation (PQ):** compression rather than a search structure. Each vector is
  split into `m` sub-vectors and each sub-vector is replaced by the id of its nearest centroid
  in a small codebook (typically 256 entries, one byte). Distances are approximated from
  lookup tables. Usually combined with IVF (IVF-PQ).

| Index | Recall | Query latency | Memory | Build cost | Updates | Typical use |
|---|---|---|---|---|---|---|
| Flat (exact) | 100% | Linear in N | Full vectors | None | Trivial | Small corpora, ground truth for evaluation |
| HNSW | Very high, tunable via `efSearch` | Very low | Full vectors plus graph links (highest) | Slow build | Inserts fine; deletes are tombstones needing compaction | Latency-critical search that fits in RAM |
| IVF-Flat | High, tunable via `nprobe` | Low to medium | Full vectors plus centroids | Needs training (k-means) | Easy appends; re-train when distribution drifts | Large corpora with moderate memory |
| IVF-PQ | Lower; improved by re-scoring | Low | Smallest (a few bytes to tens of bytes per vector) | Training for cells and codebooks | Easy appends | Very large corpora, memory-bound |
| Disk-based graph | High | Low, bounded by SSD reads | Small RAM footprint, vectors on SSD | Slow build | Varies by implementation | Corpora larger than RAM |

Every row is a point on the same three-way trade-off: **recall, latency and memory**. Tuning a
parameter such as `efSearch` or `nprobe` moves you along the recall-latency curve; switching
family or adding quantisation moves the memory axis. A common pattern is compressed vectors in
memory for candidate generation followed by re-scoring the top candidates with full-precision
vectors from disk.

## 8. Filtering: pre-filter versus post-filter

```mermaid
flowchart TD
    Start["Query with filter"] --> Estimate{"How selective is the filter"}
    Estimate -->|"Matches very few documents"| Exact["Filter first then exact scan of matches"]
    Estimate -->|"Matches most documents"| Post["ANN search then drop non-matching results"]
    Estimate -->|"In between"| InSearch["Filter-aware ANN traversal"]
    Exact --> Merge["Top k results"]
    Post --> Merge
    InSearch --> Merge
```

| Approach | How | Works well when | Breaks when |
|---|---|---|---|
| Post-filter | Run ANN for top-k, then remove items failing the filter | Filter keeps most documents | Selective filter leaves fewer than k results, sometimes none |
| Pre-filter then exact search | Compute the matching set, brute-force over it | Filter is very selective (small matching set) | Matching set is large: brute force is too slow |
| In-search (filter-aware) traversal | Check the filter while walking the graph or cells | Medium selectivity | Highly selective filters can disconnect the graph and hurt recall |
| Partitioned indexes | One index or shard per tenant or category | Filter is a low-cardinality partition key | Many tiny partitions waste resources |

Access-control filters are usually selective and must never be applied as a best-effort
post-filter that silently returns too few results. A query planner that estimates filter
selectivity and picks a strategy per query is the mature answer.

## 9. Reranking with cross-encoders

A bi-encoder compresses a document into one vector before it ever sees the query. A
**cross-encoder** feeds the query and the document through the model together, so every query
token can attend to every document token. It is far more accurate and far more expensive: one
forward pass per query-document pair, with nothing precomputed.

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Search service
    participant L as Lexical index
    participant V as Vector index
    participant X as Cross encoder
    C->>S: Query with filters
    S->>L: BM25 top 100
    S->>V: ANN top 100
    L-->>S: Lexical candidates
    V-->>S: Dense candidates
    S->>S: Fuse with RRF and keep top 50
    S->>X: Score 50 query document pairs in one batch
    X-->>S: Relevance scores
    S-->>C: Top 10 results
```

| Stage | Model type | Items scored | Cost per item | Purpose |
|---|---|---|---|---|
| Retrieval | BM25 and bi-encoder with ANN | Whole corpus (via indexes) | Tiny | High recall |
| Reranking | Cross-encoder | Tens to low hundreds | High | High precision at the top |
| Optional final stage | LLM or business rules | A handful | Highest | Diversity, freshness, policy |

Rerank depth is a direct latency and cost knob: scoring 50 pairs costs roughly half as much as
100. Pick the depth where the evaluation metric stops improving. Late-interaction models (one
vector per token, scored with a cheap max-similarity operation) sit between bi-encoders and
cross-encoders in both quality and cost, at the price of a much larger index.

## 10. Sizing considerations

Work through sizing out loud; the arithmetic matters more than the exact figures. The numbers
below are **illustrative assumptions**, not benchmarks.

- **Raw vector memory** = number of vectors x dimensions x bytes per dimension.
  100 million vectors x 768 dimensions x 4 bytes (float32) = about 307 GB.
- **HNSW overhead:** graph links add memory on top of the raw vectors, growing with `M`. Budget
  for noticeably more than the raw size and confirm with a test build.
- **Scalar quantisation** to 1 byte per dimension cuts the 307 GB to about 77 GB.
- **Product quantisation** at 64 bytes per vector cuts it to about 6.4 GB, with a recall cost
  that re-scoring partly recovers.
- **Lower dimensionality** (a smaller model, or truncating embeddings from a model trained to
  support truncation) reduces memory and distance-computation time linearly.
- **Sharding:** split by document hash or tenant; every query fans out to all shards and merges
  the top-k, so tail latency is set by the slowest shard. Replicate for throughput and
  availability.
- **Lexical index:** size depends on text length and stored fields; it normally lives on disk
  with the hot parts in the page cache.
- **Write path:** HNSW inserts are CPU-heavy; separate indexing nodes from query nodes or build
  segments offline and swap them in.

## 11. Failure modes and mitigations

| Failure mode | Symptom | Mitigation |
|---|---|---|
| Vocabulary mismatch | Paraphrased queries return nothing useful | Add dense retrieval; query expansion |
| Identifier blindness | Exact codes or SKUs not found by vector search | Keep the lexical leg; boost exact-match fields |
| Poorly calibrated fusion | One retriever dominates every result list | Use RRF, or learn weights on labelled queries |
| Recall loss from ANN settings | Relevant items missing versus exact search | Measure recall against a flat index sample; raise `efSearch` or `nprobe` |
| Filtered search returns too few results | Empty or short result lists for restricted users | Selectivity-aware planning; pre-filter with exact search for small sets |
| Embedding model drift or mismatch | Relevance collapses after a deployment | Version indexes and encoders together; blue-green index swap |
| Tombstone build-up | Latency and memory grow after many deletes | Scheduled compaction or segment rebuilds |
| Domain shift | Good on general text, poor on in-house jargon | Fine-tune or change the embedding model; rely more on lexical; add a reranker |
| Reranker latency spikes | Tail latency breaches the budget | Cap rerank depth, batch on GPU, time out and fall back to fused order |
| Hot shard | One shard slow, whole query slow | Rebalance, hedge requests, replicate |

## 12. What interviewers probe at senior and staff level

- **Justify hybrid with concrete query examples**, not with "it is better".
- **RRF versus score fusion:** why raw BM25 and cosine scores cannot be added directly, and when
  you would invest in learned fusion.
- **The recall-latency-memory triangle:** which index you would choose at 1 million, 100
  million and several billion vectors, and what you give up each time.
- **Filtered ANN:** why post-filtering fails for selective filters and how a planner chooses a
  strategy.
- **Measuring ANN recall** separately from end-to-end relevance, using exact search as ground
  truth.
- **Operational depth:** zero-downtime re-indexing, embedding-model upgrades, deletes,
  multi-tenancy and shard fan-out tail latency.
- **Cost reasoning:** where a reranker pays for itself and how deep to rerank.
- **Evaluation:** recall@k, MRR and nDCG on a labelled set (definitions in
  [evals-and-guardrails.md](evals-and-guardrails.md)), plus online metrics such as click-through.

## 13. Summary

- Lexical finds exact terms; dense finds meaning; production systems run both.
- RRF is the robust default for fusion: `sum 1 / (k + rank)`.
- Choose the ANN index from the recall, latency and memory budget, then tune parameters against
  measured recall.
- Treat filters as part of query planning, not an afterthought.
- Retrieve wide for recall, rerank narrow for precision.

Related reading: [production-rag.md](production-rag.md) shows where this retrieval layer sits
in a full pipeline.
