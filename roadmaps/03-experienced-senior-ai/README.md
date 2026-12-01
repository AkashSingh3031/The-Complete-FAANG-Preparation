# Roadmap 3 - Experienced / Senior / AI Engineering

**For:** SDE-3, senior, staff and AI/ML engineers with 3-8+ years of experience.
**Outcome:** you can lead a high-level design discussion, design an LLM-backed system, and demonstrate scope and judgement in leadership rounds.
**Time:** about 10 weeks at 8-10 hours a week, alongside maintenance-level coding practice.

At this level the interview stops being about whether you know the building blocks and becomes about **which trade-off you choose, why, and what you would watch in production**.

```mermaid
flowchart LR
    A["Weeks 1-2<br/>Trade-off foundations"] --> B["Weeks 3-6<br/>HLD case studies"]
    B --> C["Weeks 7-8<br/>AI / LLM system design"]
    C --> D["Weeks 9-10<br/>Leadership, negotiation, mocks"]
    A -. "2-3 coding problems a week throughout" .-> D
```

## How expectations change with level

| Dimension | SDE-2 | Senior | Staff and above |
|---|---|---|---|
| Problem framing | Solves the problem as stated | Clarifies requirements and narrows scope | Reframes the problem; identifies what matters to the business |
| Design depth | A working architecture | Justified choices, bottlenecks identified | Evolution over time, migration paths, organisational impact |
| Trade-offs | Names them when asked | Volunteers them, with numbers | Makes a decision under ambiguity and states what would change it |
| Failure handling | Mentions retries | Designs for partial failure, idempotency, backpressure | Blast radius, degradation modes, operability |
| Behavioral scope | Own tasks | Team and project outcomes | Multiple teams, long-term direction, growing others |

## Track 1 - Trade-off foundations (weeks 1-2)

Read the [trade-off matrices](../../content/system-design/hld-distributed-systems/trade-off-matrices.md) until you can reproduce each table from memory and, more importantly, say when each option is the wrong choice.

| Topic | The decision you must be able to defend |
|---|---|
| Storage | Relational vs key-value vs document vs wide-column vs graph, from access patterns |
| Consistency | Where strong consistency is required and where eventual is acceptable |
| Replication and partitioning | Leader-based vs leaderless; range vs hash vs consistent hashing |
| Caching | Which strategy, and how you invalidate |
| Communication | Synchronous call vs queue vs event stream; delivery guarantees and idempotency |
| Fan-out | Write-time vs read-time, and the hybrid for skewed workloads |

Also revisit the general framework in [System design: start here](../../content/system-design/README.md) and, if your fundamentals are rusty, the [DBMS](../../content/cs-fundamentals/dbms-and-sql/README.md) and [networking](../../content/cs-fundamentals/computer-networks/README.md) notes.

## Track 2 - HLD case studies (weeks 3-6)

Index: [HLD and distributed systems](../../content/system-design/hld-distributed-systems/README.md). Each case study follows one structure (requirements, estimation, API, data model, architecture, deep dives, failure modes, trade-offs) and ends with what is expected at each level. All scale numbers in them are stated assumptions for the exercise, not real company figures.

| Week | Case studies | The hard part to master |
|---|---|---|
| 3 | [URL shortener](../../content/system-design/hld-distributed-systems/case-studies/url-shortener.md), [Distributed rate limiter](../../content/system-design/hld-distributed-systems/case-studies/distributed-rate-limiter.md) | ID generation, caching, atomic counters under concurrency |
| 4 | [News feed](../../content/system-design/hld-distributed-systems/case-studies/news-feed.md), [Notification system](../../content/system-design/hld-distributed-systems/case-studies/notification-system.md), [Typeahead](../../content/system-design/hld-distributed-systems/case-studies/typeahead-autocomplete.md) | Fan-out, queues and retries, low-latency read paths |
| 5 | [Messaging (WhatsApp-like)](../../content/system-design/hld-distributed-systems/case-studies/whatsapp-messaging.md), [Ride hailing (Uber-like)](../../content/system-design/hld-distributed-systems/case-studies/uber-ride-hailing.md) | Delivery guarantees and ordering; geospatial indexing and matching |
| 6 | [Video streaming (YouTube-like)](../../content/system-design/hld-distributed-systems/case-studies/youtube-video-streaming.md), [Payment ledger](../../content/system-design/hld-distributed-systems/case-studies/payment-ledger.md), [Web crawler](../../content/system-design/hld-distributed-systems/case-studies/web-crawler.md) | Transcoding pipelines and CDNs; idempotency and double-entry invariants; politeness and deduplication |

**How to practise:** set a 45-minute timer, design the system on paper from the problem statement alone, then compare with the case study section by section. Record what you missed. Repeat the same problem a week later.

## Track 3 - AI / LLM system design (weeks 7-8)

Index: [AI / LLM system design](../../content/system-design/ai-llm-system-design/README.md). These rounds add concerns classic HLD does not have: non-deterministic output, evaluation, cost and latency per token, and safety.

| Order | Document | You should be able to |
|---|---|---|
| 1 | [Production RAG](../../content/system-design/ai-llm-system-design/production-rag.md) | Design ingestion through answer generation, including freshness and access control |
| 2 | [Hybrid search](../../content/system-design/ai-llm-system-design/hybrid-search.md) | Explain when lexical and dense retrieval each fail, and how fusion and reranking help |
| 3 | [LLM serving and inference](../../content/system-design/ai-llm-system-design/llm-serving-and-inference.md) | Reason about time-to-first-token, batching, caching, routing and GPU cost |
| 4 | [Evals and guardrails](../../content/system-design/ai-llm-system-design/evals-and-guardrails.md) | Define offline and online evaluation and a regression gate |
| 5 | [Agentic sandboxes](../../content/system-design/ai-llm-system-design/agentic-sandboxes.md) | Design isolation, least privilege and approval for an agent that executes code or tools |

Build one small system to ground the theory: the RAG project in the [project blueprints](../02-intermediate-sde/project-blueprints.md) is enough.

## Track 4 - Leadership, behavioral and negotiation (weeks 9-10)

Senior loops weight this round heavily; a strong design round does not compensate for stories that show only individual-contributor scope.

| Resource | Use it for |
|---|---|
| [STAR and CARL frameworks](../../content/behavioral-and-career/star-and-carl-frameworks.md) | Structuring stories; the senior / staff examples show the expected scope |
| [Amazon Leadership Principles](../../content/behavioral-and-career/amazon-leadership-principles.md) | Mapping two stories to each principle |
| [Company rubrics](../../content/behavioral-and-career/company-rubrics.md) | What Google and Meta are commonly described as looking for |
| [Question bank](../../content/behavioral-and-career/question-bank.md) | Rehearsal |
| [Resume and ATS guide](../../content/behavioral-and-career/resume-ats-guide.md) | Rewriting bullets around impact and scope |
| [Salary negotiation guide](../../content/behavioral-and-career/salary-negotiation-guide.md) | Compensation structure and negotiation scripts |

Stories a senior candidate needs, at minimum: a technical decision made with incomplete information; a disagreement with a peer or manager and how it resolved; a project that failed and what changed afterwards; influencing a team you did not manage; and growing another engineer.

## Keep coding sharp

Two or three problems a week is enough at this stage. Prioritise the experienced-level and Layer 3 material in [`content/dsa/problems`](../../content/dsa/problems/README.md) ([Trapping Rain Water](../../content/dsa/problems/trapping-rain-water/problem.md), [Median of Two Sorted Arrays](../../content/dsa/problems/median-of-two-sorted-arrays/problem.md)) and re-code one [LLD design](../../content/system-design/lld-machine-coding/README.md) from scratch.

## Readiness check

- [ ] For any case study, you can present requirements, estimation, architecture and two deep dives in 40 minutes without notes.
- [ ] For every major component you name, you can say what fails when it is down and how the system degrades.
- [ ] You can design a RAG system and explain how you would measure and improve its quality.
- [ ] You have 10 stories with clear personal actions and measurable outcomes, at least four of them at team or cross-team scope.
- [ ] You know your target compensation range and how you will respond to the first number you are given.

Further reading by level: [resources](../../content/resources/README.md).
