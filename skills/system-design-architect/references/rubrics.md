# Scoring rubrics

Score each dimension 1-4 and give one sentence of evidence from the session.

| Score | Meaning |
|---|---|
| 1 | Missing or wrong |
| 2 | Present after prompting, or shallow |
| 3 | Solid and unprompted |
| 4 | Unprompted, with trade-offs and consequences explained |

## HLD

| Dimension | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Requirements and scope | Starts designing immediately | Lists features only | Functional and non-functional, with out-of-scope | Prioritises them and ties later decisions back to them |
| Estimation | None | Numbers without consequence | Correct arithmetic that sizes a component | Uses the numbers to rule designs in or out |
| API and data model | Absent | Tables listed without access patterns | Keys and queries match the access patterns | Justifies store choice and discusses indexing and partitioning |
| Architecture | Boxes without flow | A plausible diagram, cannot trace a request | Traces the main flows end to end | Clear responsibilities, no unjustified components |
| Deep dive | Cannot go deeper | Describes a technology, not the problem | Solves the hard part correctly | Compares approaches and handles concurrency and edge cases |
| Reliability | Not mentioned | "Add replicas" | Identifies single points of failure, retries, idempotency | Degradation modes, blast radius, backpressure, monitoring |
| Trade-offs and communication | Presents one option as obviously right | Names trade-offs when asked | Volunteers trade-offs | States the decision, what would change it, and drives the session |

## LLD / machine coding

| Dimension | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Requirements | Codes immediately | Partial use cases | Clear scope and actors | Identifies the extension points before coding |
| Modelling | One large class | Classes without clear responsibilities | Cohesive classes, sensible relationships | Encapsulated state, dependencies on abstractions |
| Patterns | Forced or absent | Named but misapplied | Used where they remove a real problem | Can say why the simpler alternative was not enough |
| Working code | Does not run | Runs for the happy path | Core flow works with edge cases | Clean, readable, handles invalid input |
| Extensibility | Change requires rewriting | Change touches many classes | A new variant is one new class | Demonstrates it live when asked |
| Testing | None | Manual run only | A few meaningful tests | Tests edge and failure cases; injectable clock or dependencies |
| Concurrency (if in scope) | Ignored | Mentions a lock | Correct locking for shared state | Discusses contention and alternatives |

## AI / LLM system design

| Dimension | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Problem framing | Jumps to "use an LLM" | States the task | Defines success and failure for a user | Questions whether an LLM is needed for each part |
| Data and retrieval | Ignored | "Embed and search" | Chunking, indexing, filtering, freshness | Hybrid retrieval, reranking, access control, with trade-offs |
| Serving | Single API call | Mentions latency | Time to first token, streaming, caching, fallbacks | Batching, routing between models, capacity and cost model |
| Evaluation | None | "Test it manually" | Offline set with retrieval and answer metrics | Regression gate, online metrics, judge calibration |
| Safety | None | Mentions moderation | Input and output guardrails, prompt-injection awareness | Least privilege for tools, human approval for irreversible actions |
| Cost and latency | Not mentioned | Qualitative | Estimates with stated assumptions | Identifies the dominant cost and how to reduce it |
| Trade-offs and communication | As for HLD | | | |

## Expectations by level

| Level | Typical passing profile |
|---|---|
| SDE-2 | Mostly 3s on requirements, architecture and code; 2s acceptable on reliability and estimation |
| Senior | 3s across the board with 4s on the deep dive and trade-offs; drives the session |
| Staff | 4s on trade-offs and reliability; reframes the problem, discusses evolution, migration and operational cost |

These bands describe how such rounds are commonly assessed. Real rubrics differ by company and are not public.
