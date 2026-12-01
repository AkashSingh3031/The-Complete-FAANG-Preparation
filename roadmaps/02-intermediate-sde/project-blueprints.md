# Project Blueprints

Four projects, one per domain, each specified the way a small team would: scope, architecture, data model, milestones and a definition of done. Build **one** of them fully. The goal is a project you can defend in a 20-minute deep-dive, not a list of four half-built repositories.

## What an interviewer looks for in a project

| Area | Question they are really asking |
|---|---|
| Scope | Did you decide what *not* to build? |
| Architecture | Can you draw it and justify each box? |
| Data | Why this schema and this database? What are the access patterns? |
| Correctness | How do you know it works? (tests, validation, error handling) |
| Trade-offs | What did you give up, and what would you change at 100x the load? |
| Ownership | Which part was hard, and what did you personally do about it? |

## Common definition of done (all four)

- [ ] README with a diagram, setup that works from a clean clone, and a "decisions and trade-offs" section
- [ ] Automated tests for the core logic, run in CI on every push
- [ ] Input validation and meaningful error responses
- [ ] Configuration and secrets come from environment variables; nothing sensitive is committed
- [ ] A short demo (deployed link or recorded walkthrough)

---

## 1. Web - URL shortener with analytics

**Why:** small enough to finish, rich enough to discuss hashing, caching, rate limiting and database indexing. It also maps directly to a standard HLD question.

**Scope**

| In | Out |
|---|---|
| Create a short link (optional custom alias, optional expiry) | User-generated landing pages |
| Redirect with correct HTTP status | Paid plans, teams |
| Click analytics: count per day, referrer, country from a header if present | Real-time dashboards |
| Accounts with login; users see only their own links | Social login (stretch) |
| Per-user and per-IP rate limiting | |

```mermaid
flowchart LR
    U["Browser"] --> API["REST API"]
    API --> C["Cache<br/>short code to URL"]
    API --> DB["Relational database<br/>users, links"]
    API --> Q["Queue or background task"]
    Q --> A["Analytics table<br/>aggregated clicks"]
```

**Data model**

| Table | Key columns | Notes |
|---|---|---|
| `users` | `id`, `email` (unique), `password_hash` | Store a salted hash, never the password |
| `links` | `id`, `code` (unique index), `target_url`, `owner_id`, `expires_at`, `created_at` | `code` is the lookup key for every redirect |
| `clicks_daily` | (`link_id`, `day`) primary key, `count` | Aggregate instead of storing every click row |

**Design decisions to make and document**

- Short code generation: base-62 of a counter (short, predictable) vs random string (unpredictable, needs a collision check). State which and why.
- Redirect status: `301` is cached by browsers (fewer requests, analytics undercount) vs `302`/`307` (every click reaches you).
- Recording a click must not slow down the redirect: do it asynchronously.
- Validate target URLs (scheme allow-list) so the service cannot be used to redirect to `javascript:` URLs.

**Milestones**

1. Create and redirect, with tests for the code generator and expiry.
2. Accounts and ownership checks.
3. Cache in front of the lookup; measure before and after.
4. Asynchronous click recording and the analytics endpoint.
5. Rate limiting (reuse the algorithms from the [rate limiter design](../../content/system-design/lld-machine-coding/rate-limiter/README.md)).

**Deep-dive questions:** How do you guarantee two requests never get the same code? What happens when the cache is down? How would you shard `links`? Compare with the [URL shortener case study](../../content/system-design/hld-distributed-systems/case-studies/url-shortener.md).

Related source in this repository: [`content/projects/web`](../../content/projects/web).

---

## 2. Mobile - offline-first expense tracker

**Why:** shows that you understand local persistence, sync and conflict handling, which is what separates a real mobile app from a screen that calls an API.

**Scope**

| In | Out |
|---|---|
| Add, edit, delete expenses with category and date | Bank integrations |
| Works fully offline; syncs when a connection returns | Multi-currency conversion |
| Monthly summary by category with a chart | Shared budgets (stretch) |
| Local notifications for a monthly budget limit | |

```mermaid
flowchart TD
    UI["Screens and view models"] --> R["Repository layer"]
    R --> L["Local database<br/>source of truth for the UI"]
    R --> S["Sync worker"]
    S --> API["Backend API"]
    API --> DB["Server database"]
```

**Design decisions to make and document**

- The UI reads only from the local database; the network never blocks a screen.
- Every record has a client-generated UUID, an `updated_at` timestamp and a `deleted` flag (soft delete), so creates, updates and deletes can all be synced.
- Conflict rule: last-write-wins by `updated_at` is acceptable here; say what it loses (a concurrent edit on two devices) and when you would need something stronger.
- Money is stored as integer minor units.
- Sync requests are idempotent: sending the same change twice must not create two records.

**Milestones**

1. Local CRUD with a repository layer and unit tests.
2. Summary screen and chart.
3. Backend with a `changes since <timestamp>` endpoint.
4. Background sync with retry and exponential backoff.
5. Conflict handling test: edit the same expense on two devices while offline.

**Deep-dive questions:** What if the device clock is wrong? How do you sync deletes? How do you migrate the local schema when you ship version 2?

Related source in this repository: [`content/projects/mobile`](../../content/projects/mobile) (Android weather app in Java, iOS places app in Swift).

---

## 3. AI / ML - question answering over your own documents (RAG)

**Why:** retrieval-augmented generation is the most common applied-LLM system, and building one forces you to deal with chunking, retrieval quality and evaluation, not just an API call.

**Scope**

| In | Out |
|---|---|
| Ingest PDF / Markdown files | Fine-tuning a model |
| Chunk, embed and index them | Multi-user access control (stretch) |
| Answer questions with citations to source chunks | Agents and tool use |
| An evaluation set with measured retrieval quality | |

```mermaid
flowchart LR
    D["Documents"] --> P["Parse and chunk"]
    P --> E["Embed"]
    E --> V["Vector index"]
    Q["Question"] --> QE["Embed question"]
    QE --> V
    V --> K["Top-k chunks"]
    K --> G["LLM with a grounded prompt"]
    G --> A["Answer with citations"]
```

**Design decisions to make and document**

- Chunk size and overlap: try at least two settings and report retrieval quality for each.
- Retrieval: dense only vs hybrid (keyword plus dense). See [hybrid search](../../content/system-design/ai-llm-system-design/hybrid-search.md).
- The prompt must instruct the model to answer only from the provided context and to say "not found in the documents" otherwise.
- Retrieved text is untrusted input: a document can contain instructions aimed at the model (prompt injection). State how you limit the damage.

**Evaluation is the core of this project**

| Metric | What it tells you | How to compute it |
|---|---|---|
| Recall@k | Did the right chunk make it into the top k? | 30-50 hand-written questions, each labelled with the chunk that answers it |
| Answer correctness | Is the final answer right? | Compare against your reference answers by hand for a sample |
| Groundedness | Is every claim supported by a retrieved chunk? | Manual check on a sample; note the failure cases |

**Milestones**

1. Ingestion and chunking with tests on tricky documents (tables, headings).
2. Indexing and top-k retrieval; build the evaluation set; record Recall@5.
3. Answer generation with citations.
4. Improve retrieval (chunking, hybrid, reranking) and show the metric before and after.
5. A small web or command-line interface.

**Deep-dive questions:** Why did retrieval fail on your worst questions? How would you keep the index fresh? What does it cost per query? Read [production RAG](../../content/system-design/ai-llm-system-design/production-rag.md) and [evals and guardrails](../../content/system-design/ai-llm-system-design/evals-and-guardrails.md).

Related source in this repository: [`content/projects/ai-ml`](../../content/projects/ai-ml) (classical ML and computer-vision notebooks).

---

## 4. Blockchain - crowdfunding smart contract with a web front end

**Why:** a contained problem that demonstrates the things blockchain interviews test: state machines on-chain, handling value safely, and thorough testing, because deployed contracts cannot be patched.

**Scope**

| In | Out |
|---|---|
| Create a campaign with a goal and a deadline | Tokens / governance |
| Contribute funds | Mainnet deployment (use a local chain or a public testnet) |
| Creator withdraws if the goal is met by the deadline | Upgradable proxies |
| Contributors reclaim funds if it is not | |

```mermaid
stateDiagram-v2
    [*] --> Active: createCampaign
    Active --> Active: contribute before deadline
    Active --> Successful: deadline passed and goal met
    Active --> Failed: deadline passed and goal not met
    Successful --> Closed: creator withdraws
    Failed --> Failed: contributor refunds own share
    Closed --> [*]
```

**Design decisions to make and document**

- Follow checks-effects-interactions: update balances **before** sending funds, so a malicious receiver cannot re-enter and withdraw twice.
- Refunds use the pull pattern (each contributor withdraws their own share) instead of looping over all contributors, which could run out of gas.
- Use the block timestamp only for coarse deadlines, and say why it is not precise.
- Emit an event for every state change so the front end can show history without extra storage.

**Milestones**

1. Contract with the state machine above.
2. Unit tests for every transition, including each revert condition and a re-entrancy attempt.
3. Deployment script for a local chain.
4. Minimal front end: connect a wallet, list campaigns, contribute, withdraw or refund.
5. A written security review of your own contract: the attacks you considered and how each is prevented.

**Deep-dive questions:** What can the campaign creator do that they should not be able to? What happens if a withdrawal transfer fails? What is stored on-chain vs off-chain, and why?

Related source in this repository: [`content/projects/blockchain`](../../content/projects/blockchain).

---

## Presenting the project

Prepare a five-minute walkthrough in this order: the problem, the architecture diagram, one hard decision and its trade-off, how you tested it, and what you would change. Then prepare honest answers to "what does not work?" and "what would break first under load?".

Back to the [intermediate roadmap](README.md).
