# Case Study: Notification System

> This is an interview-style reference design for a multi-channel notification platform. It is not a description of how any real company's system works. Every scale number below is an assumption chosen for the exercise.

Related reading: [trade-off matrices](../trade-off-matrices.md) for message delivery semantics, queues versus streams and rate limiting choices.

## 1. Problem statement and clarifying questions

Design a shared platform that other services call to notify users through mobile push, email, SMS and an in-app inbox. It must respect user preferences, survive failures of third-party providers, and avoid sending the same notification twice.

Questions to ask before designing:

- Which channels are required, and which third-party providers deliver them?
- What kinds of notification exist: transactional (one-time passwords, order updates), social (likes, mentions) and marketing (campaigns)? Do they have different urgency?
- What latency is expected for each kind?
- Can users opt out per category and per channel? Are there quiet hours?
- Are bulk sends to millions of users required?
- Is delivery tracking (delivered, opened, clicked) required?

## 2. Requirements

### Functional

- Accept a notification request for one user, a list of users, or a segment.
- Deliver through push, email, SMS and in-app inbox, chosen from the notification type and the user's preferences.
- Render content from versioned templates with localisation.
- Enforce preferences, quiet hours, and per-user frequency caps.
- Retry transient failures. Record the final status of each attempt.
- Scheduled sends at a future time.

### Non-functional

- Latency: transactional notifications handed to the provider within 5 seconds at p99. Marketing sends may take minutes to hours.
- Reliability: no accepted notification is silently dropped. Delivery is at-least-once internally, with deduplication so that a user does not receive duplicates.
- Isolation: a 10-million-user campaign must not delay a one-time password.
- Availability 99.99 percent for accepting requests.
- Scalable across channels independently. Provider rate limits are respected.

### Out of scope

- Deciding who should be notified about what (the callers' business logic), building marketing segments, content authoring tools, the provider networks themselves.

## 3. Back-of-the-envelope estimation

All inputs are assumptions for this exercise, not real company figures.

| Input (assumed) | Value |
|---|---|
| Daily active users | 100 million |
| Notifications per user per day, all channels | 10 |
| Channel mix | push 70 percent, in-app 15 percent, email 12 percent, SMS 3 percent |
| Peak-to-average ratio | 10 (campaign bursts) |
| Stored record per notification (metadata and status) | 1 KB |
| Status retention | 30 days |
| Push sends per worker per second (provider round trip of about 100 ms, 50 concurrent requests) | 500 |
| Devices per user | 1.5 |

Arithmetic:

- Notifications: 100,000,000 x 10 = 1 billion per day = about 11,600 per second on average, about 116,000 at peak.
- Push: 1,000,000,000 x 0.70 = 700 million per day. Push provider calls: 700 million x 1.5 devices = 1.05 billion per day = about 12,150 per second on average.
- Email: 120 million per day. SMS: 30 million per day. In-app: 150 million per day.
- Push workers for the average rate: 12,150 / 500 = about 25. For a peak of 10 times that: about 250. This is why campaigns are spread over time instead of being sized for.
- Status storage: 1,000,000,000 x 1 KB = 1 TB per day x 30 days = 30 TB.
- Queue backlog for a 10-million-user campaign at 20,000 push sends per second: 10,000,000 x 1.5 / 20,000 = 750 seconds, about 12.5 minutes.
- Preference lookups: one per notification = 11,600 per second on average, served from a cache.

What the numbers say: the average rate is modest, but bursts are an order of magnitude larger and are created by the business itself. Queues that absorb bursts, strict priority separation, and throughput limits imposed by providers shape the design more than raw request volume.

## 4. API design

```text
POST /v1/notifications
  headers: Idempotency-Key
  body: {
    type: "order_shipped",                 // maps to category, priority, default channels, template
    recipients: { user_ids: ["u_42"] },    // or { segment_id: "seg_9" } for bulk
    data: { order_id: "8812", eta: "2026-12-03" },
    send_at: null,                         // optional schedule
    dedup_key: "order_shipped:8812",       // optional business-level dedup
    ttl_seconds: 86400                     // drop if not sent in time
  }
  202: { notification_id, status: "ACCEPTED" }

GET  /v1/notifications/{notification_id}         -> per-recipient, per-channel status
GET  /v1/users/{user_id}/inbox?cursor=...        -> in-app notifications
PUT  /v1/users/{user_id}/preferences
  body: { categories: { marketing: { push: false, email: true } },
          quiet_hours: { start: "22:00", end: "07:00", tz: "Asia/Kolkata" } }
POST /v1/users/{user_id}/devices                 body: { platform, push_token }
POST /v1/providers/{provider}/callbacks          // delivery receipts, bounces, unsubscribes
```

The API returns 202 after the request is durably recorded. Delivery is asynchronous.

## 5. Data model and storage choice

| Data | Store | Key | Why |
|---|---|---|---|
| Notification request | Relational or document store | `notification_id` | The durable record of what was accepted. Moderate volume |
| Per-recipient delivery status | Wide-column store with TTL | partition `user_id`, clustering `(created_at, notification_id, channel)` | 1 TB per day of append-heavy rows, read by user or by id, expiring after 30 days |
| In-app inbox | Wide-column store | partition `user_id`, clustering `created_at DESC` | "Latest N for user", plus an unread counter |
| User preferences | Relational, read through a cache | `user_id` | Small, read on every send, must be correct for opt-outs |
| Device tokens | Key-value or relational | `user_id` to list of (device_id, platform, token, last_seen) | Updated by apps. Invalid tokens are pruned from provider feedback |
| Templates | Relational, versioned, cached in workers | `(template_id, version, locale)` | Changed rarely, read constantly |
| Work queues | Durable message queues per channel and priority | n/a | Buffering, retry, back-pressure |
| Dedup keys and frequency counters | In-memory key-value store with TTL | `dedup:{user}:{key}`, `freq:{user}:{category}:{window}` | Fast atomic set-if-absent and increment |
| Scheduled sends | Relational table indexed by `send_at`, or a delay queue | `send_at` | Polled by a scheduler in time buckets |

## 6. High-level architecture

```mermaid
flowchart LR
    Callers["Internal services and campaign tools"] --> API["Notification API"]
    API --> ReqDB["Request store"]
    API --> Intake["Intake queue"]
    Scheduler["Scheduler"] --> Intake
    Intake --> Orchestrator["Orchestrator workers"]
    Orchestrator --> Prefs["Preference and device service (cached)"]
    Orchestrator --> Templates["Template renderer"]
    Orchestrator --> Limits["Dedup and frequency cap store"]
    Orchestrator --> PushHigh["Push queue high priority"]
    Orchestrator --> PushLow["Push queue low priority"]
    Orchestrator --> EmailQ["Email queues"]
    Orchestrator --> SmsQ["SMS queues"]
    Orchestrator --> InboxDB["In-app inbox store"]
    PushHigh --> PushWorkers["Push workers"]
    PushLow --> PushWorkers
    EmailQ --> EmailWorkers["Email workers"]
    SmsQ --> SmsWorkers["SMS workers"]
    PushWorkers --> PushProviders["Mobile push providers"]
    EmailWorkers --> EmailProviders["Email providers"]
    SmsWorkers --> SmsProviders["SMS providers"]
    PushWorkers --> StatusStream["Delivery status stream"]
    EmailWorkers --> StatusStream
    SmsWorkers --> StatusStream
    Callbacks["Provider callbacks"] --> StatusStream
    StatusStream --> StatusDB["Delivery status store"]
    PushWorkers --> DLQ["Dead-letter queues"]
```

Stages:

- **API** validates, authenticates the caller, applies per-caller quotas, persists the request and enqueues it. Nothing slow happens here.
- **Orchestrator** expands recipients, loads preferences and devices, decides channels, applies dedup, frequency caps and quiet hours, renders the template, and enqueues one task per (recipient, channel, device) on the right queue.
- **Channel workers** call providers, handle provider-specific errors, retry, and emit status events.

## 7. Key flow: sending one push notification reliably

```mermaid
sequenceDiagram
    participant S as Calling service
    participant A as Notification API
    participant Q as Intake queue
    participant O as Orchestrator
    participant P as Preference service
    participant D as Dedup store
    participant CQ as Push queue
    participant W as Push worker
    participant V as Push provider

    S->>A: POST notification with idempotency key
    A->>A: Persist request
    A->>Q: Enqueue
    A-->>S: 202 accepted
    Q->>O: Deliver request
    O->>P: Preferences and devices for user
    P-->>O: Push allowed with two device tokens
    O->>D: Set dedup key if absent
    alt key already present
        D-->>O: Exists
        O->>O: Drop as duplicate and record status
    else new
        D-->>O: Stored
        O->>CQ: Enqueue one task per device with rendered payload
        O->>Q: Acknowledge request
        CQ->>W: Deliver task
        W->>V: Send with provider message id derived from task id
        alt accepted
            V-->>W: Success
            W->>CQ: Acknowledge task
        else transient error or throttled
            V-->>W: Retryable error
            W->>CQ: Requeue with backoff delay
        else token invalid
            V-->>W: Unregistered
            W->>P: Remove device token
            W->>CQ: Acknowledge task
        end
    end
```

## 8. Deep dives

### 8.1 Reliability: at-least-once delivery without duplicate notifications

Every hop between stages is a durable queue with explicit acknowledgement. A worker acknowledges a message only after its work, including enqueueing to the next stage, has succeeded. A crash therefore causes redelivery, never loss. Redelivery creates the duplicate problem, which is handled in layers.

| Layer | Duplicate source | Defence |
|---|---|---|
| API | Caller retries after a timeout | `Idempotency-Key` stored with the request under a unique constraint. A retry returns the original `notification_id` |
| Business level | Two services, or one buggy service, send the same logical event | Optional `dedup_key` per user with a TTL, stored with an atomic set-if-absent |
| Orchestrator | The intake message is redelivered after a crash mid-fan-out | Task ids are deterministic: a hash of (notification_id, user_id, channel, device_id). Re-enqueueing produces tasks with the same ids |
| Channel worker | The task is redelivered after the provider call succeeded but before the acknowledgement | Before sending, the worker does set-if-absent on `sent:{task_id}`. Where the provider supports it, the task id is passed as the provider's idempotency or collapse identifier |
| Device | Two messages still arrive | A collapse key lets the device replace instead of stack. The client ignores a `notification_id` it has already shown |

There is an unavoidable gap: if the worker crashes after the provider accepted the message and before `sent:{task_id}` is recorded, a retry may send again. Recording the marker first gives the opposite risk, a marker without a send. The choice is made per category. Transactional messages prefer a possible duplicate. Marketing messages prefer a possible miss, so the marker is written first. Stating this choice explicitly is what an interviewer is looking for.

Retries:

- Transient provider errors and timeouts are retried with exponential backoff and jitter, up to a limit or until the notification's time-to-live expires. A one-time password that is 10 minutes late should be dropped, not delivered.
- Throttling responses slow the whole worker pool for that provider through a shared token bucket, not just the one task.
- Permanent errors (invalid token, hard bounce, unsubscribed number) are never retried. They update device or contact state so that the next send skips them.
- Tasks that exhaust their retries go to a dead-letter queue with the error attached, for inspection and replay.

### 8.2 Priority, isolation and fairness

One queue for everything fails the "campaign must not delay a one-time password" requirement, because a 15-million-task backlog would sit in front of urgent messages.

- **Separate queues per channel and per priority class** (high for transactional, medium for social, low for marketing), with dedicated worker capacity for the high class that is never lent out. Low-priority workers scale on backlog.
- **Provider capacity is a shared resource.** If a provider allows R requests per second, the high class gets a reserved share and the low class gets what is left. A rate limiter per provider and per class enforces the split. See the [distributed rate limiter](distributed-rate-limiter.md).
- **Campaign pacing:** bulk sends are expanded gradually. The orchestrator pages through the segment and enqueues at a controlled rate instead of creating 15 million tasks at once. This keeps queues short, spreads load on the services users open in response, and allows a campaign to be paused or cancelled midway.
- **Per-caller quotas** at the API stop one internal team's bug from flooding everyone.
- **Per-user protections**, checked in the orchestrator in this order: category opt-out, channel opt-out, quiet hours (defer to the end of the window in the user's time zone, or drop if the time-to-live expires first), and a frequency cap per category through an atomic counter with a window TTL. Security-critical notifications bypass quiet hours and caps but never legal opt-outs.

### 8.3 Channel-specific behaviour and provider failover

| Channel | Characteristics | Design consequence |
|---|---|---|
| Mobile push | Best-effort delivery by the platform. Tokens expire or rotate. Small payload limits | Keep the payload small and fetch details in the app. Prune invalid tokens from feedback. Use collapse keys. Do not rely on push alone for critical messages |
| Email | Slow, with reputation-based deliverability. Bounces and complaints arrive later through callbacks | Warm up sending domains, authenticate them, process bounces and unsubscribes into a suppression list that is checked before every send |
| SMS | Expensive per message, with regional regulation and per-number throughput limits | Use for high-value messages only. Enforce a cost budget. Route by country to the right provider |
| In-app inbox | Fully under our control. Read when the user opens the app | Write directly to the inbox store. It also serves as the durable fallback when push is undeliverable |

Provider failover: each channel has a primary and a secondary provider behind a common interface. A circuit breaker per provider opens on an elevated error rate or latency and shifts traffic. Because a timeout does not prove that the message was not sent, failing over an in-flight task can duplicate it. For that reason failover applies to tasks that were not yet attempted, and timed-out tasks are retried against the same provider first when the category is duplicate-sensitive.

Channel fallback for critical messages is an orchestrated sequence: send push, wait for a delivery receipt or an in-app acknowledgement for N seconds, then fall back to SMS. This needs the status stream to feed back into a small state machine per notification.

Delivery tracking: provider callbacks and worker results are written to a status stream and folded into the status store by `(notification_id, user_id, channel)`. Status only moves forward (queued, sent, delivered, opened, failed), which makes out-of-order and duplicate callbacks harmless.

## 9. Bottlenecks, failure modes and mitigations

| Failure or bottleneck | Effect | Mitigation |
|---|---|---|
| Provider outage | Sends for a channel fail | Circuit breaker, secondary provider, queue retention. Drop on time-to-live expiry. In-app fallback |
| Provider throttling | Backlog grows | Shared rate limiter matched to provider limits. Campaign pacing. Reserved share for high priority |
| Worker crash mid-task | Task redelivered | Idempotent task ids and sent-markers |
| Orchestrator crash mid-fan-out for a segment | Partial expansion | Checkpointed pagination per campaign. Deterministic task ids make re-expansion safe |
| Dedup store unavailable | Cannot check duplicates | Transactional: send anyway (fail open). Marketing: pause (fail closed) |
| Preference cache stale after an opt-out | User receives an unwanted message | Invalidate on write. Short TTL. Re-check opt-out in the channel worker for marketing just before sending |
| Queue backlog from a campaign | Delays | Priority separation, autoscaling on queue depth, pacing, ability to pause |
| Poison message | Worker crash loop | Retry limit and dead-letter queue |
| Invalid tokens accumulate | Wasted provider calls, reputation damage | Remove on provider feedback. Expire devices not seen for months |
| Time-zone errors in quiet hours | Messages at night | Store the user's time zone. Compute windows in the orchestrator. Test daylight-saving transitions |
| Status store write load | Lag in tracking | Batch writes from the stream. Status is eventually consistent by design |

## 10. Trade-offs and alternatives rejected

| Decision | Chosen | Alternative rejected | Reason |
|---|---|---|---|
| Processing model | Asynchronous pipeline of durable queues | Synchronous send inside the caller's request | Provider latency and failures must not propagate to callers. Queues give retry and burst absorption |
| Delivery guarantee | At-least-once plus layered dedup | Exactly-once across provider boundaries | Not achievable across independent systems. Dedup at each boundary approximates it |
| Queue layout | Per channel and per priority | One shared queue | Isolation of urgent traffic and independent scaling per channel |
| Duplicate versus miss on worker crash | Chosen per category | One policy for all | A duplicate one-time password is harmless. A duplicate promotion is not |
| Bulk expansion | Paced, checkpointed fan-out | Enqueue all tasks immediately | Keeps queues bounded and campaigns cancellable |
| Preference checks | In the orchestrator, re-checked late for marketing | Only at the API | Preferences may change while a message waits in a queue |
| Rendering | In the orchestrator, before enqueueing to channels | In channel workers | Channel workers stay simple and fast. The cost is larger queue messages |
| Queue technology | Message queue with per-message acknowledgement, delay and dead-lettering | Partitioned event stream for work distribution | Per-message retry with delay is awkward on a log, where one slow message blocks its partition. A stream is used for the status feed, where ordering per key and replay matter |
| Push reliability | Push plus durable in-app inbox | Push alone | Platform push is best-effort |

## 11. How the answer changes by level

| Level | Expected |
|---|---|
| Intermediate (SDE-2) | Separates the API from asynchronous workers with a queue. Has per-channel workers that call third-party providers. Stores preferences, device tokens and templates. Mentions retries. |
| Senior (SDE-3) | Designs at-least-once delivery with idempotency at each hop and states where duplicates can still occur. Separates priorities so that campaigns cannot delay transactional messages. Handles provider rate limits, backoff, dead-letter queues, invalid-token pruning, time-to-live, quiet hours and frequency caps. Sizes workers from provider round-trip time. |
| Staff | Designs the platform for many internal teams: quotas, fairness, cost attribution and self-service templates with safe rollout. Covers multi-provider routing by cost and deliverability, regional compliance (consent, opt-out law, data residency), cross-channel fallback as a state machine, and observability from acceptance to device (delivery rate, time to deliver per class, duplicate rate). Explains how notification volume itself is governed so that the platform protects user attention as well as system capacity. |
