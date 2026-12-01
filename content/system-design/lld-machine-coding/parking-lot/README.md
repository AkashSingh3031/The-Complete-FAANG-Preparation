# Parking Lot

Level: beginner. Patterns: Strategy (spot allocation, pricing), Facade, dependency injection (clock).

Code: [parking_lot.py](parking_lot.py) | Tests: [test_parking_lot.py](test_parking_lot.py) | Back to the [LLD index](../README.md)

## Requirements

### Functional

- The lot has multiple floors; every floor has numbered spots of three sizes: motorcycle, car, truck.
- A vehicle may use a spot of its own size or a larger one, never a smaller one.
- On entry the lot allocates the nearest available fitting spot and issues a ticket. The allocation rule must be replaceable without touching the lot.
- On exit the driver presents the ticket id; the lot frees the spot and returns a receipt with the fee.
- Pricing is hourly per vehicle size, and every started hour is billed in full (minimum one hour).
- Errors are explicit: no fitting spot (`LotFullError`), unknown or reused ticket (`InvalidTicketError`), the same plate entering twice (`VehicleAlreadyParkedError`).
- Time comes from an injected clock so tests never depend on the wall clock.

### Out of scope

- Payment processing, refunds, lost-ticket handling.
- Reservations, EV charging spots, accessible spots, monthly passes.
- Multiple entry gates with different distances (a single entrance per floor is assumed).
- Persistence and a network API.

## Core entities

| Entity | Responsibility |
| --- | --- |
| `Size` | Ordered enum shared by vehicles and spots (`MOTORCYCLE < CAR < TRUCK`). |
| `Vehicle` | Immutable plate + size. |
| `ParkingSpot` | Immutable floor + number + size; `fits(vehicle)`. |
| `Ticket` | Immutable proof of entry: id, vehicle, spot, entry time. |
| `Receipt` | Immutable result of exit: ticket, exit time, billed hours, fee. |
| `SpotAllocationStrategy` | Chooses one spot among the free ones. |
| `PricingPolicy` | Turns a stay duration into billed hours and a fee. |
| `ParkingLot` | Facade that owns free spots and active tickets. |

## Class diagram

```mermaid
classDiagram
    class ParkingLot {
        +park(vehicle) Ticket
        +exit(ticket_id) Receipt
        +available_spots(size) int
        +is_full_for(vehicle) bool
        +set_strategy(strategy)
    }
    class SpotAllocationStrategy {
        <<interface>>
        +choose(vehicle, free_spots) ParkingSpot
    }
    class NearestSpotStrategy
    class BestFitSpotStrategy
    class PricingPolicy {
        <<interface>>
        +billed_hours(duration) int
        +fee(vehicle, duration) int
    }
    class HourlyPricing
    class ParkingSpot {
        +floor int
        +number int
        +size Size
        +fits(vehicle) bool
    }
    class Vehicle {
        +plate str
        +size Size
    }
    class Ticket {
        +ticket_id str
        +entry_time datetime
    }
    class Receipt {
        +exit_time datetime
        +billed_hours int
        +fee int
    }
    SpotAllocationStrategy <|.. NearestSpotStrategy
    SpotAllocationStrategy <|.. BestFitSpotStrategy
    PricingPolicy <|.. HourlyPricing
    ParkingLot o-- ParkingSpot
    ParkingLot --> SpotAllocationStrategy
    ParkingLot --> PricingPolicy
    ParkingLot ..> Ticket : issues
    ParkingLot ..> Receipt : returns
    Ticket --> Vehicle
    Ticket --> ParkingSpot
    Receipt --> Ticket
```

## Main flow

```mermaid
sequenceDiagram
    participant D as Driver
    participant L as ParkingLot
    participant S as SpotAllocationStrategy
    participant C as Clock
    participant P as PricingPolicy
    D->>L: park(vehicle)
    L->>S: choose(vehicle, free_spots)
    S-->>L: spot or None
    alt no fitting spot
        L-->>D: LotFullError
    else spot found
        L->>C: now
        L-->>D: Ticket
    end
    D->>L: exit(ticket_id)
    alt ticket unknown or already used
        L-->>D: InvalidTicketError
    else valid ticket
        L->>C: now
        L->>P: fee(vehicle, duration)
        P-->>L: fee
        L-->>D: Receipt
    end
```

## Key design decisions and trade-offs

| Decision | Pattern | Why | Trade-off |
| --- | --- | --- | --- |
| Allocation rule behind `SpotAllocationStrategy` | Strategy | "Nearest", "best fit" and any future rule differ only in how one spot is picked; the lot's bookkeeping stays untouched. | The strategy receives all free spots, so a simple strategy is a linear scan. A faster strategy needs its own index. |
| Pricing behind `PricingPolicy` | Strategy | Rate cards change far more often than parking mechanics. | Two small interfaces instead of one hard-coded formula. |
| Clock passed in as a callable | Dependency injection | Tests advance time explicitly; no sleeping, no flaky tests. | Callers must supply a clock (for production, `datetime.now`). |
| `Ticket`, `Receipt`, `ParkingSpot`, `Vehicle` are frozen dataclasses | Value objects | They can be handed to callers without risk of the caller corrupting lot state. | Occupancy cannot live on the spot; the lot tracks it in a `free` dict instead. |
| Fee depends on vehicle size, not spot size | Policy choice | A car pushed into a truck spot because car spots ran out should not pay the truck rate. | A lot that wants to charge by spot only needs a different `PricingPolicy`. |
| Money is an `int` of minor units | - | No rounding errors. | Formatting for display is the caller's job. |
| The lot double-checks the strategy's answer | Defensive facade | A buggy custom strategy cannot hand out an occupied or too-small spot. | One extra dictionary lookup per entry. |

## Complexity

`S` is the number of spots.

| Operation | Time | Notes |
| --- | --- | --- |
| `park` | O(S) | Linear scan of free spots by the bundled strategies. |
| `exit` | O(1) | Dictionary lookups plus constant pricing arithmetic. |
| `available_spots` | O(S) | O(1) when no size filter is given. |
| Space | O(S) | Free map plus active tickets. |

To make `park` O(log S), keep one min-heap of `(floor, number)` per spot size and pop from the smallest heap that fits; the Strategy interface hides that change from `ParkingLot`.

## Concurrency considerations

- `park` and `exit` each run under one `threading.Lock`, so "pick a spot" and "mark it taken" are atomic: two gates can never hand out the same spot, and one ticket cannot be paid twice.
- The lock is coarse (one per lot). That is correct and simple; with many gates you would shard by floor or by size, at the cost of a more complicated "nearest across floors" rule.
- In a multi-process deployment the same invariant moves to the database: a conditional update such as "set occupied where spot is free" or a unique constraint on the active ticket per spot.

## How an interviewer extends this

| Follow-up | How the design accommodates it |
| --- | --- |
| Different pricing for weekends, or first hour free | Add a new `PricingPolicy`; `ParkingLot` is unchanged. |
| Multiple entrances | Give the strategy the entrance id and precomputed distances; still one `choose` call. |
| EV or accessible spots | Add an attribute to `ParkingSpot` and a requirement to `Vehicle`; `fits` is the single place that compares them. |
| Display boards with free counts per floor | Publish an event from `park` and `exit` (Observer) and keep counters per floor. |
| Reservations | Add a `reserved_until` map consulted before a spot is offered to the strategy. |
| Lost ticket | Look the active ticket up by plate (the lot already tracks parked plates) and apply a penalty policy. |

## Run the tests

From the repository root:

```bash
.venv/bin/pytest content/system-design/lld-machine-coding/parking-lot -q
```
