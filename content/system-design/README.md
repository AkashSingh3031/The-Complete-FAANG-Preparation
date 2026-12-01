# System Design

System design interviews test whether you can turn a vague product requirement into a
design that works, and explain the trade-offs you made on the way. This section is split
by the kind of interview you will face.

| Track | Asked at | What is evaluated |
|---|---|---|
| [Low-Level Design & Machine Coding](lld-machine-coding/README.md) | SDE-1, SDE-2 | Class modelling, SOLID, design patterns, clean and extensible code written in 60-90 minutes |
| [High-Level Design & Distributed Systems](hld-distributed-systems/README.md) | SDE-2, SDE-3, Staff | Scalability, storage choices, consistency, failure handling, capacity estimation |
| [AI / LLM System Design](ai-llm-system-design/README.md) | Senior, Staff, ML/AI roles | Retrieval pipelines, model serving, evaluation, cost and latency budgets |

## Which track should you start with?

- **Beginner (0-1 YOE):** start with LLD. You are rarely asked HLD, and LLD builds the object-oriented habits everything else depends on.
- **Intermediate (1-3 YOE):** both LLD and HLD. Expect one machine-coding round and one HLD round.
- **Experienced (3-8+ YOE):** HLD in depth, plus the AI/LLM track if the role touches ML infrastructure or LLM products.

## A framework that works for any design question

Use the same order every time. Interviewers follow it too.

1. **Clarify requirements (3-5 min).** Split them into *functional* (what the system does) and *non-functional* (scale, latency, availability, consistency). Write them down and get agreement before designing.
2. **Estimate scale (2-3 min).** Users, requests per second, read:write ratio, data size per year. The numbers decide the design: 100 requests/second and 100,000 requests/second need different systems.
3. **Define the API.** A handful of endpoints or method signatures. This pins down what "done" means.
4. **Design the data model.** Entities, relationships, access patterns. Choose storage *after* you know the access patterns, not before.
5. **Draw the high-level design.** Clients, load balancer, services, databases, caches, queues. Keep it to one diagram.
6. **Deep-dive on the hard part.** Every problem has one or two: the feed fan-out, the unique ID generator, the hot partition. Spend most of your time here.
7. **Address bottlenecks and failures.** What happens when a node, a region or a dependency dies? Where is the single point of failure?
8. **State the trade-offs.** Say what you gave up and why (for example, "eventual consistency on the like counter in exchange for write throughput").

## Core numbers worth memorising

| Quantity | Approximate value |
|---|---|
| Seconds in a day | 86,400 (round to 10^5) |
| 1 million requests/day | about 12 requests/second |
| Main-memory reference | ~100 ns |
| SSD random read | ~100 µs |
| Network round trip within a data centre | ~0.5 ms |
| Network round trip across continents | ~150 ms |
| 1 KB x 1 million | 1 GB |

## Common mistakes

- Jumping to the architecture before agreeing on requirements.
- Naming technologies ("use Kafka", "use Redis") without saying what problem they solve here.
- Designing for a scale the requirements never asked for.
- Never mentioning failure: no retries, no idempotency, no monitoring.
- Not stating trade-offs. There is no perfect design, only a justified one.

## What is in each track

- **LLD:** five designs (LRU cache, parking lot, rate limiter, Splitwise, elevator), each with Python code and unit tests that run in CI.
- **HLD:** trade-off matrices and ten case studies with architecture and sequence diagrams. Scale numbers in them are stated assumptions, not real company figures.
- **AI / LLM:** production RAG, hybrid search, LLM serving and inference, agentic sandboxes, evals and guardrails.

Study plans that sequence this material: [intermediate roadmap](../../roadmaps/02-intermediate-sde/README.md) (LLD) and [experienced roadmap](../../roadmaps/03-experienced-senior-ai/README.md) (HLD and AI).
