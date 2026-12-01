# Case Study: Ride-Hailing System (like Uber)

> This is an interview-style reference design for a ride-hailing system like Uber. It is not a description of how any real company's system works. Every scale number below is an assumption chosen for the exercise.

Related reading: [trade-off matrices](../trade-off-matrices.md) for partitioning, consistency and delivery semantics.

## 1. Problem statement and clarifying questions

Design the backend that lets a rider request a ride, matches the request to a nearby available driver, and tracks the trip from pickup to drop-off.

Questions to ask before designing:

- Which ride types are in scope: single rider only, or shared rides and scheduled rides too?
- Is matching "nearest available driver" or optimised over a batch of requests?
- How fresh must driver positions be, and how often can the driver app report location?
- One city, one country or global? Do trips cross region boundaries?
- Are pricing, surge and payments part of this design or separate systems we call?
- What must never happen? (Typical answer: one driver assigned to two trips, or a rider charged for a trip that never started.)

## 2. Requirements

### Functional

- Drivers go online or offline and stream their location while online.
- A rider sees nearby drivers and a fare and time estimate, then requests a ride.
- The system offers the request to a suitable driver. The driver accepts or declines within a timeout.
- Both parties see the trip state and live driver position until completion.
- Trip history is stored for riders, drivers and support.

### Non-functional

- Matching latency: a driver offer is sent within 2 seconds of the request at p99.
- Location freshness: positions used for matching are at most 10 seconds old.
- Consistency: a driver is assigned to at most one active trip. A trip has at most one driver. Trip state transitions are never lost.
- Availability: 99.99 percent for request and matching in a region. Location updates may be dropped under overload.
- Regional isolation: an outage in one region does not affect others.

### Out of scope

- Payment processing and ledger (see [payment ledger](payment-ledger.md)).
- Surge pricing model, routing engine internals, fraud detection, shared rides, driver onboarding.
- Push notification delivery (see [notification system](notification-system.md)).

## 3. Back-of-the-envelope estimation

All inputs are assumptions for this exercise, not real company figures.

| Input (assumed) | Value |
|---|---|
| Trips per day | 20 million |
| Drivers online at peak | 1.5 million |
| Drivers online on average | 1 million |
| Location ping interval | 4 seconds |
| Size of one location record | 100 bytes |
| Size of one trip record | 2 KB |
| Peak-to-average ratio for trip requests | 5 |

Arithmetic:

- Trip requests: 20,000,000 / 86,400 s = about 231 per second on average. Peak = 231 x 5 = about 1,160 per second.
- Location writes at peak: 1,500,000 drivers / 4 s = 375,000 writes per second.
- Location writes on average: 1,000,000 / 4 = 250,000 per second.
- Location history volume: 250,000 x 100 bytes = 25 MB per second = 25 x 86,400 = 2.16 TB per day before compression.
- Trip storage: 20,000,000 x 2 KB = 40 GB per day = about 14.6 TB per year.
- Live location index size: 1,500,000 drivers x about 200 bytes including index overhead = 300 MB.

What the numbers say: the live index is tiny and fits in memory on one machine, so the hard part of location is the write rate (375,000 per second), not the data size. Trip traffic is modest (about 1,000 per second), so it can afford strong consistency.

## 4. API design

Rider and driver apps talk to an API gateway. Location and offers use a persistent connection (WebSocket or gRPC stream) so the server can push.

```text
POST /v1/rides/estimate
  body: { pickup: {lat, lng}, dropoff: {lat, lng}, ride_type }
  200:  { fare_range, eta_seconds, quote_id }

POST /v1/rides
  headers: Idempotency-Key
  body: { quote_id, pickup, dropoff, ride_type }
  201:  { trip_id, status: "REQUESTED" }

POST /v1/rides/{trip_id}/cancel
GET  /v1/rides/{trip_id}            -> trip state, driver, live position

POST /v1/drivers/me/status          body: { state: "ONLINE" | "OFFLINE" }
POST /v1/offers/{offer_id}/accept
POST /v1/offers/{offer_id}/decline
POST /v1/rides/{trip_id}/events     body: { type: "ARRIVED" | "STARTED" | "COMPLETED", seq }

Stream (driver to server):  LocationUpdate { driver_id, lat, lng, heading, speed, ts, seq }
Stream (server to driver):  RideOffer { offer_id, trip_id, pickup, expires_at }
Stream (server to rider):   TripUpdate { trip_id, status, driver_position }
```

`Idempotency-Key` on ride creation prevents a retried request on a flaky mobile network from creating two trips.

## 5. Data model and storage choice

| Data | Store | Key | Why |
|---|---|---|---|
| Trip | Relational, sharded by region | `trip_id` | State machine with invariants. Needs conditional updates and transactions. About 1,000 writes per second fits easily |
| Driver state (availability, current trip) | Same relational shard, or a strongly consistent key-value store | `driver_id` | Compare-and-set on availability is what prevents double assignment |
| Live location index | In-memory store, sharded by region | cell id to set of driver ids, plus driver id to latest position | Rewritten every 4 seconds per driver. Loss is tolerable because the next ping repairs it |
| Location history | Append-only log, then wide-column or object storage | `(trip_id or driver_id, ts)` | 2.16 TB per day, write-heavy, read by time range |
| Rider and driver profiles | Relational | user id | Low volume, relational queries |

Trip row (simplified):

```text
trip(trip_id PK, rider_id, driver_id NULL, status, pickup, dropoff,
     quote_id, version, created_at, updated_at)
driver_state(driver_id PK, status, current_trip_id NULL, offer_id NULL,
             offer_expires_at NULL, version)
```

Allowed trip transitions: `REQUESTED -> MATCHED -> DRIVER_ARRIVED -> IN_PROGRESS -> COMPLETED`, with `CANCELLED` reachable from any state before `IN_PROGRESS`. Every transition is a conditional update on `(trip_id, expected_status, version)`.

## 6. High-level architecture

```mermaid
flowchart LR
    RiderApp["Rider app"] --> Gateway["API gateway"]
    DriverApp["Driver app"] --> ConnGW["Connection gateway (persistent streams)"]
    Gateway --> TripSvc["Trip service"]
    Gateway --> EstimateSvc["Estimate service"]
    ConnGW --> LocationSvc["Location service"]
    LocationSvc --> GeoIndex["In-memory geo index (per region)"]
    LocationSvc --> LocationLog["Location event log"]
    LocationLog --> HistoryStore["Location history store"]
    TripSvc --> TripDB["Trip and driver-state DB (per region)"]
    TripSvc --> Dispatch["Dispatch (matching) service"]
    Dispatch --> GeoIndex
    Dispatch --> Routing["Routing and ETA service"]
    Dispatch --> TripDB
    Dispatch --> ConnGW
    EstimateSvc --> Routing
    EstimateSvc --> GeoIndex
    TripSvc --> Events["Trip event stream"]
    Events --> Downstream["Payments, notifications, analytics"]
```

Component responsibilities:

- **Connection gateway** holds one long-lived stream per online driver and per rider with an active trip. A session registry maps user id to gateway instance so other services can push to a user.
- **Location service** validates pings, writes the latest position to the geo index, and appends to the log. The two writes are independent: the index write is best-effort, the log is for history and trip path reconstruction.
- **Dispatch service** owns matching: candidate search, ranking by estimated arrival time, reserving a driver and sending the offer.
- **Trip service** owns the trip state machine and publishes each transition to an event stream so payments and notifications react without being called synchronously.

## 7. Key flow: ride matching

```mermaid
sequenceDiagram
    participant R as Rider app
    participant T as Trip service
    participant D as Dispatch service
    participant G as Geo index
    participant DB as Trip and driver DB
    participant C as Connection gateway
    participant Dr as Driver app

    R->>T: POST rides with idempotency key
    T->>DB: Insert trip status REQUESTED
    T-->>R: 201 trip id
    T->>D: Match trip
    D->>G: Drivers in cells around pickup
    G-->>D: Candidate driver ids and positions
    D->>D: Rank candidates by estimated arrival time
    D->>DB: Reserve best driver if status is AVAILABLE
    alt reservation succeeded
        DB-->>D: Driver status OFFERED with expiry
        D->>C: Push ride offer
        C->>Dr: Ride offer
        Dr->>C: Accept offer
        C->>D: Accept offer
        D->>DB: Set trip MATCHED and driver ON_TRIP in one transaction
        D-->>R: Trip update with driver details
    else driver already taken
        DB-->>D: Zero rows updated
        D->>D: Try next candidate
    end
    Note over D,DB: If the offer expires the driver returns to AVAILABLE and the next candidate is tried
```

## 8. Deep dives

### 8.1 Geospatial indexing

The query is "available drivers near point P", asked about 1,000 times per second, over a set that receives 375,000 updates per second. A B-tree on latitude and longitude cannot answer a two-dimensional proximity query efficiently, so the plane is divided into cells and drivers are indexed by cell id.

| Option | How it works | Strength | Weakness |
|---|---|---|---|
| Geohash | Interleaves latitude and longitude bits into a string. A shared prefix means a shared rectangle | Simple. Works with any sorted key-value store. Prefix length sets precision (6 characters is roughly 1.2 km by 0.6 km) | Cells are rectangles whose size varies with latitude. Two close points can sit on opposite sides of a boundary and share no prefix, so neighbours must always be queried |
| Quadtree | Recursively splits a square into four until each leaf holds at most K points | Adapts to density: small cells downtown, large cells in suburbs | A dynamic in-memory tree. Rebalancing under a high update rate needs care |
| Hexagonal hierarchical cells (H3-style) | Tiles the sphere with hexagons at fixed resolutions | Every neighbour is at the same distance from the centre, so "ring of radius k" approximates a circle well | Needs a library. Parent and child cells do not nest exactly |

Design chosen: fixed-resolution cells (hexagonal, or geohash with neighbour lookup) with an in-memory map.

- `cell_id -> set(driver_id)` and `driver_id -> (lat, lng, cell_id, ts, status)`.
- On a ping, compute the new cell. If it differs from the stored cell, remove the driver from the old set and add to the new one. Most pings do not change cell, so most updates touch only the per-driver record.
- A query computes the rider's cell, reads that cell and its ring of neighbours, and widens the ring until it has enough candidates or reaches a maximum radius.
- Entries carry a timestamp. A driver with no ping for 15 seconds is treated as stale and skipped, then evicted by a TTL.
- Straight-line distance is only the candidate filter. Final ranking calls the routing service for road-network arrival time for the top 10 to 20 candidates, because a driver 300 metres away across a river can be 10 minutes away.

Sharding: partition the index by region or city, not by hash of driver id, because queries are local. A region's 300 MB index fits on one node. It is replicated to two or more nodes for availability and to spread query load. A dense city can be split further by coarse parent cell, with queries near a border fanning out to the adjacent shard.

### 8.2 Preventing double assignment

Two dispatch workers can pick the same driver for two trips at the same moment, because the geo index is eventually consistent and says nothing reliable about availability. The index only proposes candidates. The decision is made in the strongly consistent driver-state store:

```text
UPDATE driver_state
   SET status = 'OFFERED', offer_id = :offer, offer_expires_at = now() + 15s,
       version = version + 1
 WHERE driver_id = :driver AND status = 'AVAILABLE';
```

Exactly one of two concurrent statements updates a row. The loser sees zero rows affected and moves to its next candidate. Acceptance is a second conditional step in one transaction: the trip moves from `REQUESTED` to `MATCHED` only if it has no driver, and the driver moves from `OFFERED` with the matching `offer_id` to `ON_TRIP`. A late accept after expiry fails the condition and the driver app is told the offer is gone. An expired offer is released by a sweeper, or lazily by treating `OFFERED` with a past expiry as `AVAILABLE` in the `WHERE` clause.

Keeping trip and driver state in the same regional shard makes this a local transaction. That is the reason to shard by region instead of by trip id.

### 8.3 Location ingestion at 375,000 writes per second

- Pings travel over the existing persistent connection, which avoids a TLS handshake and HTTP overhead per update.
- Each ping carries a client sequence number. The location service drops out-of-order pings instead of overwriting a newer position with an older one.
- Under overload the service sheds load deliberately: it keeps only the latest ping per driver in a small buffer and drops the rest. The delivery guarantee for the index is at-most-once by design, because a newer ping supersedes a lost one within 4 seconds.
- The log is partitioned by driver id so one driver's pings stay ordered. Consumers build the trip path used for fare calculation and feed analytics. This path needs at-least-once delivery, with deduplication by `(driver_id, seq)`.
- The driver app adapts its interval: every 4 seconds while available or on a trip, much less often when stationary.

## 9. Bottlenecks, failure modes and mitigations

| Failure or bottleneck | Effect | Mitigation |
|---|---|---|
| Geo index node lost | Candidates missing for that shard | Replicas serve reads. The index rebuilds from live pings within a few seconds, with no restore step |
| Connection gateway node lost | Its drivers disconnect | Clients reconnect with backoff and jitter to another node. Session registry entries expire by TTL. Pending offers time out and are re-dispatched |
| Trip database primary lost | Trip writes stall in that region | Synchronous standby and automatic failover. Requests retry using the idempotency key |
| Dispatch worker crashes mid-match | Trip stuck in `REQUESTED` | Matching is driven by a durable queue of unmatched trips with a visibility timeout. Another worker picks it up. Reservation is idempotent on `offer_id` |
| Demand spike after an event | Not enough drivers, repeated retries | Widen the search radius in steps, cap match attempts, tell the rider "no drivers available", and let pricing act on supply (out of scope) |
| Driver app offline in a tunnel | Stale position | Staleness cut-off in the index. During a trip the app buffers pings and uploads the batch on reconnect |
| Hot cell (airport, stadium) | One cell holds thousands of drivers | Cap candidates per query, use a finer resolution for dense areas, apply airport queue rules |
| Region outage | All flows in that region stop | Regions are independent. Active trips fail over to a standby region only if trip data is replicated across regions, which is a cost decision |

## 10. Trade-offs and alternatives rejected

| Decision | Chosen | Alternative rejected | Reason |
|---|---|---|---|
| Location index storage | In-memory, rebuilt from pings | Durable database with a geospatial index | 375,000 writes per second of data that is obsolete in 4 seconds does not justify disk durability |
| Cell scheme | Fixed-resolution cells with neighbour rings | Dynamic quadtree | Simpler under heavy updates and easy to shard. Density is handled by ring expansion and candidate caps |
| Source of truth for availability | Strongly consistent driver-state row | Availability flag inside the geo index | The index is eventually consistent. Using it for assignment allows double dispatch |
| Sharding key for trips | Region | Hash of trip id | Keeps trip and driver rows in one shard, so reservation is a local transaction |
| Matching style | Greedy per request with ranked candidates | Global batch optimisation every few seconds | Easier to reason about and enough for the stated requirement. Batching is a staff-level extension |
| Downstream integration | Trip events on a stream | Synchronous calls to payments and notifications | A slow downstream must not block trip state changes. Consumers can replay |
| Location delivery to the index | At-most-once, drop on overload | At-least-once with retries | Retrying stale positions adds load exactly when the system is overloaded |

## 11. How the answer changes by level

| Level | Expected |
|---|---|
| Intermediate (SDE-2) | Clear requirements and estimates. Separates location, matching and trip services. Explains why a plain latitude and longitude index is inadequate and proposes geohash or a grid with neighbour lookup. Models the trip as a state machine in a database. |
| Senior (SDE-3) | Identifies that location is a write-rate problem and makes it in-memory and lossy on purpose. Prevents double assignment with a conditional update and explains the race. Handles offer timeouts, reconnects and idempotent ride creation. Chooses the shard key with a reason. Ranks by road-network arrival time, not straight-line distance. |
| Staff | Discusses regional cell architecture and blast radius, capacity per region, and failover of active trips. Compares greedy matching with batched assignment as an optimisation problem and its effect on wait time. Covers graceful degradation order (drop location precision before refusing ride requests), observability (match rate, time to match, offer acceptance rate) and how the design evolves to shared rides and scheduled rides without rewriting dispatch. |
