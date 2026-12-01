# AI / LLM System Design

Design interviews about systems built around large language models: retrieval pipelines,
search, model serving, agents, and the evaluation and safety layers that make them shippable.
The five documents in this folder each work through one of those areas in interview format.

## Who is asked AI system design

- **Senior and staff software engineers** interviewing for teams that build LLM-backed product
  features. The round often replaces or supplements a classic high-level design round.
- **ML engineers and applied AI engineers**, for whom it is usually a core round.
- **ML platform and infrastructure engineers**, with the emphasis on serving, capacity and cost.
- **Mid-level engineers (SDE-2)** increasingly meet a lighter version, typically "design a
  document question-answering feature", where a sound RAG pipeline is the expected answer.

Beginners (0-1 YOE) are rarely asked this. Build the foundations in
[High-Level Design & Distributed Systems](../hld-distributed-systems/README.md) first: queues,
caches, sharding and failure handling are assumed knowledge here.

## How it differs from classic HLD

Everything from classic design still applies (requirements, capacity, APIs, storage, failure
handling). Five things are new.

| Dimension | Classic HLD | AI / LLM system design |
|---|---|---|
| Determinism | Same input gives the same output; tests assert exact results | Output varies between runs and changes with model or prompt versions; correctness is statistical |
| Evaluation | Unit, integration and load tests | Golden datasets, retrieval and generation metrics, judge models calibrated against people, online experiments |
| Cost and latency | Per request; mostly CPU, storage and network | Per token; input and output priced differently; time to first token and tokens per second; scarce GPU capacity |
| Data freshness | Database is the source of truth; caches are invalidated | Model knowledge is frozen at training time; fresh facts come from retrieval, so index lag becomes answer staleness |
| Safety | Authentication, authorisation, input validation | All of that, plus prompt injection, ungrounded answers, data leakage through prompts, and unsafe autonomous actions |

A useful mental shift: in a classic design the hard part is usually scale. In an LLM design
the hard part is usually **quality you can measure and failure you can contain**, with scale
and cost close behind.

## Documents

| Document | What it covers | Read it when you are asked |
|---|---|---|
| [Production RAG](production-rag.md) | Ingestion, chunking, indexing, retrieval, reranking, cited prompts, freshness, access control, caching | "Design Q&A over our documents" |
| [Hybrid Search](hybrid-search.md) | BM25 versus dense retrieval, rank fusion, ANN index families, filtering, cross-encoder reranking, sizing | "Design semantic search at scale" |
| [LLM Serving and Inference](llm-serving-and-inference.md) | Tokenisation, decoding, KV cache, batching, streaming, routing, caching, GPU autoscaling, cost model | "Design an inference platform" |
| [Agentic Systems and Sandboxes](agentic-sandboxes.md) | Agent loop, tool contracts, code-execution isolation, credentials, approvals, prompt-injection threat model | "Design a coding or task agent" |
| [Evals and Guardrails](evals-and-guardrails.md) | Offline and online evaluation, metrics, judge models, CI gates, A/B tests, guardrails, drift, incidents | "How do you know it works and stays safe?" |

## Reading order

1. **[Production RAG](production-rag.md)** first. It is the most commonly asked design and
   introduces the vocabulary used everywhere else.
2. **[Hybrid Search](hybrid-search.md)** next, as the deep dive on the retrieval stage.
3. **[Evals and Guardrails](evals-and-guardrails.md)** third. Read it before the remaining two:
   interviewers at senior level almost always ask how you would measure the system.
4. **[LLM Serving and Inference](llm-serving-and-inference.md)** for latency, capacity and cost.
5. **[Agentic Systems and Sandboxes](agentic-sandboxes.md)** last. It builds on all four.

Short on time? Read documents 1 and 3; together they cover the most frequent question and the
most frequent follow-up.

## How each document is organised

Every document follows the same structure so you can practise answering in that order:

1. Problem framing and the clarifying questions to ask.
2. Functional and non-functional requirements.
3. Architecture with diagrams.
4. Component deep dives with trade-off tables.
5. Failure modes and mitigations.
6. What interviewers probe at senior and staff level.

## A framework for the interview

1. **Clarify the task and the cost of a wrong answer.** This decides how much grounding,
   review and guardrailing the design needs.
2. **Define quality before architecture.** State how you would measure success (for example
   retrieval recall and groundedness on a golden set).
3. **Draw the data path and the request path separately.** Most LLM systems have an offline
   pipeline (ingestion, indexing, evaluation) and an online pipeline (retrieve, generate,
   check).
4. **Budget tokens and latency per stage.** Say where time to first token goes.
5. **Name the trust boundaries.** Which inputs are untrusted (user text, retrieved documents,
   tool output) and what the model is allowed to do with them.
6. **Cover failure and degradation.** What the user sees when retrieval finds nothing, the
   model times out, or a guardrail fires.
7. **Close with trade-offs and how you would iterate** using evaluation data.

## Conventions used in this folder

- Numbers used in examples are labelled as illustrative or assumed. Hardware speeds, model
  prices and model limits change quickly; redo the arithmetic with current figures.
- The designs are vendor-neutral. Techniques are named (HNSW, BM25, microVM), products are not.
- Diagrams are written in Mermaid and render on GitHub.

Back to the [System Design overview](../README.md).
