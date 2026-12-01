# Case Study: Payment Ledger

> This is an interview-style reference design for the ledger behind a payments product. It is not a description of how any real company's system works. Every scale number below is an assumption chosen for the exercise.

Related reading: [trade-off matrices](../trade-off-matrices.md) for consistency models, delivery semantics and ID generation.

## 1. Problem statement and clarifying questions

Design the system of record that moves money between accounts: wallet top-ups, payments from a customer to a merchant, fees, refunds and payouts. It must never create or lose money, must tolerate retries from clients and from internal services, and must agree with what external banks and card processors report.

Questions to ask before designing:

- Do we hold balances ourselves (wallet or marketplace), or only orchestrate an external processor?
- Which operations are needed: authorise and capture, immediate transfer, refund, payout?
- Single currency or multi-currency with conversion?
- Who calls the API: our own services only, or merchants over the internet?
- What are the audit and retention obligations?
- Is a balance allowed to go negative for any account type?

## 2. Requirements

### Functional

- Create a transfer between two or more internal accounts, atomically.
- Hold funds (authorise), then capture or release them.
- Refund a previous transfer, fully or partially.
- Read an account's balance and its statement of entries.
- Every mutating call accepts an idempotency key and is safe to retry.
- Daily reconciliation against external settlement reports.

### Non-functional

- Correctness before everything else: the ledger always balances, and no transfer is applied twice.
- Strong consistency for balances: a successful response means the money has moved, and a later read reflects it.
- Durability: zero acknowledged writes lost, including on failover.
- Auditability: entries are immutable. Corrections are new entries.
- Latency: p99 under 300 ms for a transfer. Availability 99.99 percent. On doubt, reject and let the caller retry.

### Out of scope

- Card network integration details, fraud scoring, know-your-customer checks, tax, invoicing, currency conversion pricing.

## 3. Back-of-the-envelope estimation

All inputs are assumptions for this exercise, not real company figures.

| Input (assumed) | Value |
|---|---|
| Payments per day | 50 million |
| Ledger entries per payment (principal, fee, and so on) | 4 |
| Size of one entry row with indexes | 150 bytes |
| Size of one transaction header row | 300 bytes |
| Peak-to-average ratio | 10 (sales events) |
| Idempotency record size and retention | 500 bytes, 7 days |
| Balance reads per payment | 5 |

Arithmetic:

- Payments: 50,000,000 / 86,400 = about 579 per second on average. Peak = about 5,800 per second.
- Entries: 50,000,000 x 4 = 200 million per day = about 2,300 per second on average, 23,000 per second at peak.
- Entry storage: 200,000,000 x 150 bytes = 30 GB per day. Headers: 50,000,000 x 300 bytes = 15 GB per day. Total 45 GB per day = about 16.4 TB per year. Seven years = about 115 TB.
- Idempotency records: 50,000,000 x 7 days x 500 bytes = 175 GB.
- Balance reads: 579 x 5 = about 2,900 per second on average, 29,000 at peak.

What the numbers say: the rates are moderate. A sharded relational database handles them. The difficulty is correctness under concurrency, retries and partial failure, not throughput. Do not give up transactions to chase scale the problem does not have.

## 4. API design

```text
POST /v1/transfers
  headers: Idempotency-Key: <unique string, max 255 chars>
  body: {
    reference: "order-8812",
    currency: "USD",
    entries: [
      { account_id: "cust_42:wallet",     direction: "DEBIT",  amount_minor: 10000 },
      { account_id: "merch_7:pending",    direction: "CREDIT", amount_minor:  9700 },
      { account_id: "platform:fees",      direction: "CREDIT", amount_minor:   300 }
    ]
  }
  201: { transfer_id, status: "POSTED", posted_at }
  409: same key, request still in progress
  422: same key, different request body  |  insufficient funds  |  entries do not balance

POST /v1/holds                       -> reserve funds, returns hold_id
POST /v1/holds/{hold_id}/capture     -> turns the hold into a posted transfer
POST /v1/holds/{hold_id}/release
POST /v1/transfers/{transfer_id}/refunds   body: { amount_minor }
GET  /v1/accounts/{account_id}/balance     -> { posted_minor, held_minor, available_minor, version }
GET  /v1/accounts/{account_id}/entries?after=<cursor>&limit=100
```

Amounts are integers in the minor unit of the currency (cents). Floating point is never used for money.

## 5. Data model and storage choice

Storage: a relational database with serializable or carefully locked read-committed transactions, synchronous replication to at least one standby, sharded by account when one node is no longer enough. The invariants are multi-row, so a store with only single-key atomicity would push transaction logic into the application.

```text
account(account_id PK, owner_id, type, currency, normal_side,
        allow_negative BOOL, posted_minor BIGINT, held_minor BIGINT, version BIGINT)

transfer(transfer_id PK, reference, currency, status, created_at, posted_at,
         reverses_transfer_id NULL)

entry(entry_id PK, transfer_id FK, account_id FK, direction, amount_minor BIGINT CHECK (> 0),
      balance_after_minor BIGINT, created_at)
      INDEX (account_id, entry_id)

idempotency(key PK, caller_id, request_hash, status, response_body, transfer_id NULL,
            created_at, expires_at)
            UNIQUE (caller_id, key)

outbox(event_id PK, aggregate_id, type, payload, created_at, published_at NULL)
```

Rules enforced by the schema and the posting code:

- `entry` is append-only. No update, no delete. A database role without those privileges enforces it.
- For every transfer, the sum of debit amounts equals the sum of credit amounts, per currency.
- `account.posted_minor` is a cached projection of the entries. It can always be recomputed from `entry`, and a background job verifies that it matches.

## 6. High-level architecture

```mermaid
flowchart LR
    Client["Calling service or merchant"] --> Gateway["API gateway (auth, rate limits)"]
    Gateway --> LedgerAPI["Ledger API (stateless)"]
    LedgerAPI --> Router["Shard router"]
    Router --> ShardA["Ledger DB shard A (primary and sync standby)"]
    Router --> ShardB["Ledger DB shard B (primary and sync standby)"]
    ShardA --> Relay["Outbox relay"]
    ShardB --> Relay
    Relay --> Stream["Ledger event stream"]
    Stream --> Notifier["Webhooks and notifications"]
    Stream --> Warehouse["Analytics and reporting store"]
    Stream --> Recon["Reconciliation service"]
    External["Bank and processor settlement files"] --> Recon
    Recon --> Breaks["Break queue for operations"]
    Recon --> LedgerAPI
    Verifier["Balance verifier job"] --> ShardA
    Verifier --> ShardB
```

The ledger API is the only writer. Everything else consumes the event stream, which is fed by a transactional outbox so that an event exists if and only if the transfer committed.

## 7. Key flow: double-entry posting with an idempotency key

```mermaid
sequenceDiagram
    participant C as Client
    participant L as Ledger API
    participant DB as Ledger DB
    participant R as Outbox relay
    participant S as Event stream

    C->>L: POST transfers with Idempotency-Key K
    L->>L: Validate entries sum to zero per currency
    L->>DB: BEGIN
    L->>DB: Insert idempotency row K with request hash
    alt key K already exists
        DB-->>L: Unique violation
        L->>DB: ROLLBACK then read row K
        L-->>C: Stored response or 409 if in progress or 422 if hash differs
    else first time
        L->>DB: Lock account rows in account id order
        L->>DB: Check available balance for debited accounts
        L->>DB: Insert transfer and entries
        L->>DB: Update account balances and versions
        L->>DB: Insert outbox event
        L->>DB: Update idempotency row K with response
        L->>DB: COMMIT
        L-->>C: 201 posted
    end
    R->>DB: Poll unpublished outbox rows
    R->>S: Publish transfer posted event
    R->>DB: Mark outbox row published
```

Because the idempotency row, the entries, the balance updates and the outbox event commit in one transaction, there is no window in which the transfer exists but the key does not, or the reverse.

## 8. Deep dives

### 8.1 Idempotency

Retries are unavoidable: a client times out and cannot know whether the server committed. The idempotency key turns "at-least-once request" into "applied once".

| Situation | Behaviour |
|---|---|
| First request with key K | Insert the key and do the work in the same transaction. Store the response in the key row |
| Retry after success | The insert hits the unique constraint. Return the stored response with the same status code |
| Retry while the first is still running | The second insert blocks on the first transaction's row lock, then fails with a unique violation after it commits, and returns the stored response. With a lock timeout, return 409 so the client retries later |
| Same key, different body | Compare `request_hash`. Return 422. This catches client bugs that reuse keys |
| First attempt rolled back | The key row rolled back with it. The retry is treated as new, which is correct because nothing happened |
| Key older than retention | Treated as new. Retention (7 days here) must exceed the longest client retry window |

Design points:

- The key is scoped by caller so two merchants cannot collide.
- The check must be a unique constraint inside the transaction. "Select, then insert if missing" from the application has a race between two concurrent retries.
- When the key store and the ledger are different databases, atomicity is lost and a recovery state machine is needed (`STARTED`, `FINISHED`, with a sweeper for stuck keys). Keeping them in the same shard as the debited account avoids that.
- Calls to external systems (a bank API) cannot be inside the database transaction. Pattern: commit a `PENDING` transfer that moves money to a transit account, call the external system with its own idempotency key derived from `transfer_id`, then post a second transfer that settles or reverses. A recovery worker resumes anything left in `PENDING` by querying the external system's status.

### 8.2 Double-entry invariants and concurrency

Double-entry means every movement is recorded as at least one debit and one credit of equal total. Money is never "set", only moved, so the sum over all accounts is constant apart from accounts that represent the outside world (for example `bank:settlement`).

Invariants and where they are enforced:

| Invariant | Enforcement |
|---|---|
| Entries of a transfer balance per currency | Validation in the API, re-checked in the posting transaction, and a deferred constraint or trigger where the database supports it |
| Entries are immutable | No update or delete privilege. Reversals are new transfers linked by `reverses_transfer_id` |
| Balance equals the sum of entries | Updated in the same transaction as the entries. Verified continuously by a job that recomputes from entries |
| No overdraft unless allowed | Checked under a row lock on the account: `posted_minor - held_minor >= amount` |
| A transfer is posted at most once | Idempotency key plus unique `transfer_id` |

Concurrency control:

- Two transfers debiting the same account must not both pass the balance check on the same starting balance. Lock the account rows with `SELECT ... FOR UPDATE`, or use an optimistic update `WHERE version = :read_version` and retry on conflict.
- Always lock accounts in a fixed order (ascending `account_id`). Transfer A to B and transfer B to A taken in opposite orders would deadlock.
- **Hot accounts** such as the platform fee account are in every transfer and become a lock bottleneck at 5,800 transfers per second. Options: do not check balance on accounts that may go negative and append entries without updating the balance row, then fold balances asynchronously. Or split the account into N sub-accounts chosen by hash and sum them on read. Or batch fee entries into one periodic transfer.
- **Cross-shard transfers:** when the two accounts live on different shards, a single local transaction is not possible. Preferred approach: route through a transit account present on each shard. Step 1 on shard A debits the customer and credits `transit:A`, atomically. Step 2 on shard B debits `transit:B` and credits the merchant. Each step is a balanced local transaction, an orchestrator with durable state drives step 2 and retries it idempotently, and a non-zero transit balance older than a threshold raises an alert. Two-phase commit across shards is the alternative. It gives atomicity but holds locks across a network round trip and blocks if the coordinator fails.

### 8.3 Reconciliation

Internal consistency does not prove that the ledger matches reality. Reconciliation compares the ledger against external records.

1. Ingest settlement files or reports from each bank and processor into a staging table, keyed by the external reference.
2. Match each external line to a ledger transfer by reference, amount, currency and date window.
3. Classify the result.

| Outcome | Meaning | Action |
|---|---|---|
| Matched | Both sides agree | Mark settled. Post the settlement transfer from the pending account to the bank account |
| Missing in ledger | The external party moved money we did not record | Create a break. Often a lost callback. Post a correcting transfer after review |
| Missing externally | We recorded money that did not move | Wait for the cut-off window, then reverse or escalate |
| Amount mismatch | Fees, partial captures or currency rounding | Post an adjustment entry to a dedicated account with a reason code |
| Duplicate external line | The external party processed twice | Raise with the provider. The ledger is unaffected because of idempotency |

Additional internal checks run continuously: total debits equal total credits across the whole ledger, each account balance equals the sum of its entries, and every transit account returns to zero. Breaks go to a queue with an owner and an age metric. Nothing is ever fixed by editing an entry.

## 9. Bottlenecks, failure modes and mitigations

| Failure or bottleneck | Effect | Mitigation |
|---|---|---|
| Client timeout after commit | Client does not know the outcome | Retry with the same idempotency key returns the stored result |
| Primary database failure | Writes unavailable for seconds | Synchronous standby, automatic failover, fencing of the old primary so two primaries never accept writes |
| Lock contention on a hot account | Latency grows, timeouts | Sub-accounts, append-only posting for non-checked accounts, batching |
| Deadlocks | Aborted transactions | Deterministic lock order, short transactions, bounded retries with jitter |
| Outbox relay down | Downstream events delayed | Events remain in the outbox. Relay resumes. Consumers deduplicate by `event_id` |
| External provider timeout mid-transfer | Money state unknown | `PENDING` state with transit account. Recovery worker queries the provider and settles or reverses |
| Cross-shard step 2 fails repeatedly | Funds sit in transit | Orchestrator retries. Alert on transit age. Compensating transfer back to the source |
| Software bug posts wrong amounts | Incorrect balances | Immutable entries make the damage traceable. Fix forward with reversing transfers. The verifier job and reconciliation detect drift |
| Table growth | Slow queries and backups | Partition `entry` by time, archive closed periods to cheaper storage, keep balance snapshots per period |
| Regional disaster | Total loss of a site | Synchronous replication across zones, asynchronous to another region, with a documented recovery point and a reconciliation run after failover |

## 10. Trade-offs and alternatives rejected

| Decision | Chosen | Alternative rejected | Reason |
|---|---|---|---|
| Storage engine | Relational with ACID transactions | Eventually consistent NoSQL store | Multi-row invariants and overdraft checks need transactions. The load does not require giving them up |
| Record of truth | Immutable entries, balance as a projection | Mutable balance column only | Entries provide audit, replay and verification. A lone balance cannot explain itself |
| Money type | Integer minor units | Floating point or unscaled decimals | Binary floating point cannot represent most decimal fractions exactly |
| Idempotency state | Same database transaction as the posting | Separate cache with TTL | A separate store allows "key recorded, transfer not" or the reverse |
| Event publication | Transactional outbox plus relay | Publish to the stream, then commit, or the reverse | Dual writes can lose or invent events |
| Cross-shard transfers | Local transactions via transit accounts with an orchestrator | Two-phase commit | Avoids blocking on coordinator failure. The intermediate state is explicit and auditable |
| Replication | Synchronous to a standby | Asynchronous for lower latency | Losing an acknowledged payment is not acceptable |
| Failure stance | Reject on uncertainty | Accept and repair later | A false success moves real money. A false failure costs a retry |
| Corrections | Reversing entries | Editing or deleting rows | Preserves history and auditability |

## 11. How the answer changes by level

| Level | Expected |
|---|---|
| Intermediate (SDE-2) | Chooses a relational database and explains why. Uses a database transaction for debit and credit. Stores money as integers. Knows that retries need an idempotency key and that there should be a transactions table as well as balances. |
| Senior (SDE-3) | Designs double-entry with immutable entries and derived balances. Implements idempotency correctly: unique constraint in the same transaction, request hash, in-progress handling. Addresses lock ordering, hot accounts and overdraft races. Uses a transactional outbox. Handles external calls with a pending state and a recovery worker. Describes reconciliation and its outcomes. |
| Staff | Treats the ledger as a platform: account taxonomy, multi-currency, multi-entity books, period close and snapshots. Chooses shard boundaries to minimise cross-shard transfers and designs the transit-account orchestration with clear ownership of stuck funds. Covers disaster recovery objectives, fencing, schema and API evolution without rewriting history, controls and audit (who can post adjustments, dual approval), and the metrics that prove correctness (break count and age, verifier drift, transit balance age). |
