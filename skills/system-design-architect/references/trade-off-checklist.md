# Trade-off checklist

During feedback, check which of these decisions the design involved and whether the candidate named the trade-off. A decision that was made silently counts as missed.

| Decision | Options | Choose the first when | Cost of that choice |
|---|---|---|---|
| Data store | Relational vs key-value / document / wide-column | You need joins, transactions and ad hoc queries | Harder horizontal scaling of writes |
| Consistency | Strong vs eventual | Stale or conflicting data is unacceptable (balances, inventory) | Higher latency, lower availability during partitions |
| Replication | Single leader vs multi-leader / leaderless | Simplicity and no write conflicts matter | Write throughput and failover time limited by one leader |
| Partitioning | Hash vs range | Even load matters more than range scans | Range queries touch every partition |
| Caching | Cache-aside vs write-through | Reads dominate and some staleness is acceptable | Stale reads; a miss storm after eviction or restart |
| Communication | Synchronous call vs queue or stream | The caller needs the result now | Coupled availability; the caller waits on the slowest dependency |
| Delivery | At-most-once vs at-least-once | Losing a message is acceptable and duplicates are not | Lost work |
| Fan-out | On write vs on read | Reads vastly outnumber writes and followers are few | Expensive writes for accounts with many followers |
| Identifiers | Database sequence vs random UUID vs time-ordered id | One database and simplicity | A single point of coordination |
| Computation | Precompute vs on demand | Reads must be fast and inputs change rarely | Storage, and staleness after change |
| Search | Lexical vs dense retrieval | Exact terms, identifiers and rare words matter | Misses paraphrases and synonyms |
| LLM model | Larger vs smaller model | Quality on hard inputs matters more than cost and latency | Cost per token and time to first token |
| LLM context | Retrieval vs fine-tuning | Knowledge changes often or must be cited | Retrieval quality becomes the ceiling |
| LLD structure | Inheritance vs composition | The variants truly share an "is-a" relationship and behaviour | Rigid hierarchy when variants combine |
| LLD variation | Conditional logic vs Strategy | There are two cases that will not grow | Every new case edits existing code |

## Questions that expose an unexamined decision

- "What is the alternative, and why not that?"
- "What would make you change this decision?"
- "What does this cost you?"
- "Which requirement forced this?"
