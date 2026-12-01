# Case Study: Chat Messaging System (like WhatsApp)

> This is an interview-style reference design for a mobile messaging system like WhatsApp. It is not a description of how any real company's system works. Every scale number below is an assumption chosen for the exercise.

Related reading: [trade-off matrices](../trade-off-matrices.md) for delivery semantics, realtime transports and wide-column storage.

## 1. Problem statement and clarifying questions

Design a messaging service where users exchange text messages one-to-one and in small groups, with delivery and read receipts, and messages reach recipients who are currently offline once they reconnect.

Questions to ask before designing:

- One-to-one only, or groups too? What is the maximum group size?
- Is media (images, video, voice notes) in scope, or text only?
- Does the server keep message history forever, or only until delivery?
- Is end-to-end encryption required? That decides whether the server can read, index or re-rank content.
- Is multi-device support required (phone plus web plus tablet)?
- What ordering do users expect: per conversation, or global?

## 2. Requirements

### Functional

- Send and receive one-to-one text messages in near real time.
- Group messages for groups of up to 1,000 members.
- Receipts: sent (accepted by the server), delivered (on the recipient's device), read.
- Offline delivery: messages sent to an offline user are delivered when the user reconnects.
- Media attachments through upload and download of encrypted blobs.
- Presence: online and last-seen, best-effort.

### Non-functional

- Delivery latency: under 500 ms at p99 when both users are online.
- Durability: a message acknowledged to the sender is never lost.
- No duplicates shown to the user, and messages appear in a consistent order within a conversation.
- Availability: 99.99 percent for send and receive.
- Privacy: the server stores only ciphertext and deletes it after delivery.

### Out of scope

- Voice and video calls, stories or status posts, payments.
- Full-text search on the server (not possible with end-to-end encryption).
- The cryptographic protocol itself. The design assumes a standard double-ratchet style protocol and treats message bodies as opaque bytes.
- Spam and abuse detection.

## 3. Back-of-the-envelope estimation

All inputs are assumptions for this exercise, not real company figures.

| Input (assumed) | Value |
|---|---|
| Daily active users | 500 million |
| Messages sent per user per day | 40 |
| Average message size including envelope | 200 bytes |
| Share of daily users connected at peak | 30 percent |
| Connections per gateway server | 500,000 |
| Peak-to-average ratio | 3 |
| Messages with a media attachment | 5 percent, average 200 KB |
| Messages still undelivered after one day | 5 percent, kept up to 30 days |

Arithmetic:

- Messages per day: 500,000,000 x 40 = 20 billion.
- Average rate: 20,000,000,000 / 86,400 = about 231,000 messages per second. Peak = 231,000 x 3 = about 694,000 per second.
- Concurrent connections at peak: 500,000,000 x 0.30 = 150 million.
- Gateway servers: 150,000,000 / 500,000 = 300, plus about 30 percent headroom = about 400.
- Message throughput in bytes: 20,000,000,000 x 200 bytes = 4 TB per day passing through the inbox store.
- Steady-state inbox size: 4 TB x 0.05 x 30 days = about 6 TB, because most messages are deleted on delivery.
- Media: 20,000,000,000 x 0.05 = 1 billion objects per day x 200 KB = 200 TB per day. With 30-day retention = about 6 PB in object storage.

What the numbers say: this is a write-heavy system with very short data lifetime. The two hard resources are 150 million open connections and a store that absorbs about 700,000 writes per second and almost as many deletes.

## 4. API design

Clients keep one persistent, authenticated connection (WebSocket or a custom protocol over TLS). Frames are small binary messages.

```text
Client to server:
  Send        { client_msg_id, conversation_id, recipient_ids?, ciphertext, sent_at }
  Ack         { server_msg_id, type: "DELIVERED" | "READ" }
  Sync        { last_seen_seq_per_conversation }       // after reconnect
  Heartbeat   { }

Server to client:
  SendAck     { client_msg_id, server_msg_id, seq }     // "sent" receipt
  Deliver     { server_msg_id, conversation_id, sender_id, seq, ciphertext }
  Receipt     { server_msg_id, type: "DELIVERED" | "READ", by_user, at }
  Presence    { user_id, state, last_seen }

HTTP (media and setup):
  POST /v1/media/uploads          -> { upload_url, media_id }   // client uploads encrypted blob
  GET  /v1/media/{media_id}       -> redirect to a short-lived download URL
  GET  /v1/users/{id}/prekeys     -> public key bundle for session setup
  POST /v1/groups, PUT /v1/groups/{id}/members
```

`client_msg_id` is a unique id generated on the device. It is the idempotency key for retries.

## 5. Data model and storage choice

| Data | Store | Key | Why |
|---|---|---|---|
| Pending messages (per-user inbox) | Wide-column store | partition `recipient_id`, clustering `server_msg_id` | Very high write and delete rate, read as "all pending for user U in order". Log-structured storage handles this well |
| Dedup record | Same store or a key-value store with TTL | `(sender_id, client_msg_id)` | Makes retries idempotent |
| Session registry | In-memory key-value store with TTL | `user_id -> gateway_id` per device | Changes on every connect and disconnect. Loss is repaired by reconnects |
| Conversation and group membership | Relational or document store, cached | `group_id` | Read on every group send, written rarely |
| User profile and public keys | Relational or key-value | `user_id` | Small, read-mostly |
| Media blobs | Object storage behind a CDN | `media_id` | Large immutable objects |
| Last seen | Key-value with write-behind | `user_id` | Advisory data, eventual consistency is fine |

`server_msg_id` is a time-ordered 64-bit id (Snowflake-style), so clustering order equals arrival order at the server.

Delete-heavy workloads on log-structured stores create tombstones. Mitigations: time-bucketed partitions (`recipient_id`, day), a TTL on every row, and compaction tuned for time-windowed data, so whole files are dropped instead of being filtered row by row.

## 6. High-level architecture

```mermaid
flowchart LR
    Sender["Sender device"] --> LB["L4 load balancer"]
    Recipient["Recipient device"] --> LB
    LB --> GW["Connection gateways (stateful)"]
    GW --> Chat["Chat service (stateless)"]
    Chat --> Inbox["Inbox store (wide-column)"]
    Chat --> Registry["Session registry"]
    Chat --> GroupSvc["Group service"]
    GroupSvc --> GroupDB["Group membership DB and cache"]
    Chat --> Router["Internal message bus keyed by gateway"]
    Router --> GW
    Chat --> PushQ["Push notification queue"]
    PushQ --> PushSvc["Push sender (mobile push providers)"]
    Sender --> MediaAPI["Media service"]
    MediaAPI --> Blob["Object storage and CDN"]
    GW --> Presence["Presence service"]
    Presence --> Registry
```

Component responsibilities:

- **Connection gateway** terminates TLS, authenticates the device, holds the socket, and translates frames to internal RPCs. It keeps no message state, so it can be drained and replaced.
- **Chat service** validates the send, deduplicates, persists to the recipient's inbox, acknowledges the sender, and attempts online delivery.
- **Session registry** answers "which gateway holds user U's connection right now?".
- **Push sender** wakes an offline device through the platform's push service with a content-free notification. The device then connects and syncs.

## 7. Key flow: one-to-one message delivery with acknowledgements

```mermaid
sequenceDiagram
    participant A as Sender device
    participant GA as Gateway A
    participant CS as Chat service
    participant INB as Inbox store
    participant REG as Session registry
    participant GB as Gateway B
    participant B as Recipient device

    A->>GA: Send with client message id
    GA->>CS: Forward send
    CS->>INB: Insert dedup record if absent
    CS->>INB: Append message to inbox of B
    CS-->>GA: SendAck with server message id
    GA-->>A: SendAck shown as sent
    CS->>REG: Look up gateway for B
    alt B is online
        REG-->>CS: Gateway B
        CS->>GB: Deliver message
        GB->>B: Deliver message
        B->>GB: Ack DELIVERED
        GB->>CS: Ack DELIVERED
        CS->>INB: Delete message from inbox of B
        CS->>GA: Receipt DELIVERED
        GA->>A: Receipt DELIVERED
    else B is offline
        REG-->>CS: No session
        CS->>CS: Enqueue push notification for B
        Note over CS,INB: Message stays in the inbox until B reconnects and syncs
    end
```

The sender's acknowledgement is sent only after the inbox write is durable. That ordering is what turns "sent" into a durability promise.

## 8. Deep dives

### 8.1 Delivery guarantees: at-least-once plus deduplication

No transport gives exactly-once delivery across a mobile network. The design uses at-least-once on every hop and removes duplicates at two points.

| Hop | Failure | Recovery | Why no duplicate is shown |
|---|---|---|---|
| Sender to server | SendAck lost, client retries | Client resends with the same `client_msg_id` | Server performs an insert-if-absent on `(sender_id, client_msg_id)` and returns the original `server_msg_id` |
| Server to recipient | Deliver frame lost, or the client crashes before acknowledging | Message remains in the inbox and is resent on the next sync or after a timeout | Client keeps a set of recently seen `server_msg_id` values and ignores repeats |
| Recipient ack to server | Ack lost | Server resends the message. Client acknowledges again | Same client-side dedup. Delete in the inbox is idempotent |
| Receipt to sender | Sender offline | The receipt is itself stored in the sender's inbox as a small control message | Receipts are idempotent state updates: delivered and read only move forward |

A message is deleted from the inbox only after the recipient device acknowledges it. A gateway crash therefore never loses a message. It only delays it until the device reconnects.

Reconnect and sync: on connect, the device sends the highest sequence it has per conversation. The server streams everything in the inbox in order, in batches, and the client acknowledges batches cumulatively ("everything up to id X"), which reduces 700,000 acknowledgement writes per second to far fewer range deletes.

### 8.2 Message ordering

Device clocks cannot be trusted, and two users can send at the same instant. Requirements: every participant sees the same order within a conversation, and a user's own messages keep the order in which they were typed.

- Each sender numbers its messages per conversation with a local counter. The server and the receiving client use it to detect gaps and to keep one sender's messages in order even if frames arrive out of order.
- The server assigns `server_msg_id` at persist time. This time-ordered id is the canonical cross-sender order. Clients sort a conversation by it.
- To make ids monotonic within a conversation, all sends for one conversation are routed to the same chat-service partition by hashing `conversation_id`. That partition is a single writer for the conversation's sequence. Without this, two servers with slightly different clocks could assign ids in the opposite order to arrival.
- Clients render optimistically: a just-sent message appears at the bottom at once and is re-positioned if the server's order differs. In practice it differs only for near-simultaneous sends.

What is deliberately not promised: a global order across conversations, which nobody observes and which would need a global sequencer.

### 8.3 Groups and fan-out

For a group of N members the chat service writes the message to N - 1 inboxes. This is fan-out on write, chosen because each recipient's reconnect sync must be a single-partition read.

- Cost: with a cap of 1,000 members, one send is at most 999 inbox writes. Membership is read from a cache keyed by `group_id` with a version number.
- The fan-out is executed asynchronously after the message is durably recorded once in a per-group log. The sender's acknowledgement does not wait for all 999 writes. A worker consumes the group log and writes inboxes, retrying until done. This keeps send latency flat and makes a crash mid-fan-out recoverable.
- With end-to-end encryption, a common approach is for the sender to encrypt the message once with a group sender key that has been shared pairwise with members in advance, so the server stores one ciphertext and N - 1 pointers instead of N - 1 distinct ciphertexts. Membership changes rotate the key.
- Receipts in groups are aggregated per message on the sender's device. The server only relays them.

### 8.4 Connection management

- Each gateway holds about 500,000 mostly idle sockets. Memory per connection (buffers plus session state) is the limit, not CPU.
- Heartbeats every 30 to 60 seconds detect dead connections and keep NAT mappings alive. The session registry entry has a TTL slightly longer than the heartbeat interval.
- Deploys drain gateways gradually. Clients reconnect with exponential backoff and jitter so that 500,000 devices do not reconnect in the same second.
- Stale registry entries are harmless: if a deliver RPC to a gateway fails or the gateway reports no such session, the chat service treats the user as offline. The message is already in the inbox.

## 9. Bottlenecks, failure modes and mitigations

| Failure or bottleneck | Effect | Mitigation |
|---|---|---|
| Gateway crash | Up to 500,000 users disconnect | Automatic reconnect with jitter. No message loss because state lives in the inbox |
| Reconnect storm after a regional network event | Sync load spikes on the inbox store | Admission control at gateways, paginated sync, jittered backoff instructed by the server |
| Inbox store node loss | Reduced capacity | Replication factor 3 with quorum writes. Hinted handoff and repair |
| Tombstone build-up from deletes | Slow inbox reads | Time-bucketed partitions, TTLs, time-window compaction, range deletes from cumulative acknowledgements |
| Hot group (many active senders) | Fan-out lag | Group size cap, asynchronous fan-out workers partitioned by group id, back-pressure per sender |
| Push provider outage | Offline users are not woken | Messages still wait in the inbox. Retry the push with backoff. The client also syncs on its next foreground |
| Session registry loss | Online users look offline | Fall back to push. Gateways re-register sessions on their next heartbeat |
| User offline for months | Inbox grows without bound | 30-day TTL on pending messages and a per-user inbox quota |
| Region failure | Users in that region disconnect | Clients fail over to another region. The inbox store is replicated across regions asynchronously. Messages written but not yet replicated are delayed until the region recovers, which is the stated trade-off |

## 10. Trade-offs and alternatives rejected

| Decision | Chosen | Alternative rejected | Reason |
|---|---|---|---|
| Message retention | Store until delivered, then delete | Keep full history on the server | Matches the privacy requirement and reduces steady-state storage from petabytes to a few terabytes. The cost is that history lives only on devices and needs client backups |
| Delivery semantics | At-least-once plus idempotent dedup | At-most-once (fire and forget) | A lost message is the worst failure for a messenger |
| Inbox layout | One partition per recipient | One partition per conversation | Reconnect sync becomes one sequential read per user instead of a scatter across conversations |
| Group delivery | Fan-out on write to member inboxes | Fan-out on read from a group log | Groups are capped at 1,000, so write amplification is bounded. Reads stay simple |
| Ordering | Single writer per conversation assigns ids | Client timestamps | Device clocks are unreliable and can be changed by the user |
| Transport | Persistent bidirectional connection | Long polling | Lower latency and far fewer requests at 150 million connections |
| Routing to gateways | Session registry plus direct RPC | Broadcasting each message to all gateways | Broadcast cost grows with fleet size |
| Presence | Best-effort, eventually consistent | Strongly consistent presence | Advisory data. Strong consistency would put a quorum write on every connect and heartbeat |

## 11. How the answer changes by level

| Level | Expected |
|---|---|
| Intermediate (SDE-2) | Uses persistent connections instead of polling. Separates the stateful gateway from the stateless chat service. Stores messages for offline users and delivers on reconnect. Describes the three receipt states and a reasonable schema. |
| Senior (SDE-3) | Orders the steps correctly: persist, then acknowledge, then deliver, then delete on acknowledgement. Makes every hop idempotent and says where dedup state lives. Explains ordering without trusting client clocks. Handles group fan-out asynchronously, reconnect storms and tombstones. Sizes the gateway fleet from connection count. |
| Staff | Treats the system as a multi-region product: where a user's inbox lives, how users migrate between regions, what is lost on regional failover. Discusses multi-device (each device is a separate recipient with its own inbox and keys), the consequences of end-to-end encryption for server features, protocol evolution across old client versions, cost per user, and the SLOs to watch (send-to-deliver latency, undelivered backlog age, reconnect success rate). |
