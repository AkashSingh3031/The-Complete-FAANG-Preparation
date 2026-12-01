# Elevator System

Level: experienced. Patterns: State machine, Strategy (dispatch), Facade (controller), discrete-event simulation.

Code: [elevator.py](elevator.py) | Tests: [test_elevator.py](test_elevator.py) | Back to the [LLD index](../README.md)

## Requirements

### Functional

- One building with floors `0 .. num_floors - 1` and `N` elevators.
- Hall call: `request_pickup(floor, direction)` assigns one elevator and returns its id.
- Car call: `select_floor(elevator_id, floor)` adds a destination for that elevator.
- The dispatch rule that picks an elevator for a hall call is pluggable.
- Each elevator serves its stops in LOOK order: it keeps travelling in its current direction while stops remain ahead, then reverses. (LOOK is SCAN without the pointless trip to the end of the shaft.)
- Each elevator is a state machine with states `IDLE`, `MOVING_UP`, `MOVING_DOWN`, `DOORS_OPEN`.
- The simulation is deterministic: time advances only when `step()` is called. No threads, no sleeping.
- Invalid floors, impossible hall calls (up from the top floor, down from the ground floor) and unknown elevator ids raise explicit errors.

### Out of scope

- Car capacity and weight limits, door obstruction sensors, emergency and fire-service modes.
- Acceleration and realistic travel-time modelling.
- Destination dispatch (entering the destination in the lobby).
- Direction-aware stop filtering: a car stops at an assigned hall-call floor when it reaches it, whichever way it is travelling. The call direction is validated and passed to the dispatch strategy so a stricter strategy can use it.
- Re-assigning a hall call to another car after it was dispatched.

## Tick model

In one `step()` each elevator does exactly one of the following:

| State before the tick | What happens in the tick |
| --- | --- |
| `IDLE`, no stops | Nothing. |
| `IDLE`, has stops | Chooses a direction and moves one floor. |
| `MOVING_UP` or `MOVING_DOWN` | Moves one floor. If the new floor is a stop, the doors open. |
| `DOORS_OPEN` | Counts down. When the count reaches zero the doors close and the car becomes `IDLE` or picks its next direction; it does not move in this tick. |

A stop requested at the current floor of an idle car opens the doors immediately, without waiting for a tick.

## Core entities

| Entity | Responsibility |
| --- | --- |
| `Elevator` | One car: current floor, state, committed direction, set of pending stops, LOOK movement in `step()`. |
| `ElevatorState` | The four states of the car state machine. |
| `Direction` | `UP`, `DOWN`, `NONE`; used for travel direction and hall calls. |
| `DispatchStrategy` | Chooses a car for a hall call. |
| `NearestCarStrategy` | Lowest LOOK travel cost, ties to the lowest id. |
| `LeastLoadedStrategy` | Fewest pending stops, then nearest. |
| `ElevatorController` | Facade: validates requests, delegates to the strategy, steps all cars. |
| `ElevatorStatus` | Immutable snapshot for callers and tests. |

## Class diagram

```mermaid
classDiagram
    class ElevatorController {
        +request_pickup(floor, direction) int
        +select_floor(elevator_id, floor)
        +step()
        +run_until_idle(max_ticks) int
        +status() list
        +set_strategy(strategy)
    }
    class Elevator {
        +floor int
        +state ElevatorState
        +direction Direction
        +stops tuple
        +add_stop(floor)
        +step()
        +travel_cost(floor) int
        +status() ElevatorStatus
    }
    class DispatchStrategy {
        <<interface>>
        +choose(elevators, floor, direction) Elevator
    }
    class NearestCarStrategy
    class LeastLoadedStrategy
    class ElevatorState {
        <<enumeration>>
        IDLE
        MOVING_UP
        MOVING_DOWN
        DOORS_OPEN
    }
    class ElevatorStatus {
        +elevator_id int
        +floor int
        +state ElevatorState
        +direction Direction
        +stops tuple
    }
    ElevatorController *-- Elevator
    ElevatorController --> DispatchStrategy
    DispatchStrategy <|.. NearestCarStrategy
    DispatchStrategy <|.. LeastLoadedStrategy
    DispatchStrategy ..> Elevator : reads
    Elevator --> ElevatorState
    Elevator ..> ElevatorStatus : creates
```

## Elevator state machine

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> MOVING_UP : stop above
    IDLE --> MOVING_DOWN : stop below
    IDLE --> DOORS_OPEN : stop at current floor
    MOVING_UP --> MOVING_UP : next floor is not a stop
    MOVING_DOWN --> MOVING_DOWN : next floor is not a stop
    MOVING_UP --> DOORS_OPEN : arrived at a stop
    MOVING_DOWN --> DOORS_OPEN : arrived at a stop
    DOORS_OPEN --> DOORS_OPEN : door timer running
    DOORS_OPEN --> MOVING_UP : doors closed, LOOK picks up
    DOORS_OPEN --> MOVING_DOWN : doors closed, LOOK picks down
    DOORS_OPEN --> IDLE : doors closed, no stops left
```

## Key design decisions and trade-offs

| Decision | Pattern | Why | Trade-off |
| --- | --- | --- | --- |
| `step()` simulation instead of threads and timers | Discrete-event simulation | Fully deterministic and trivially testable: a test can assert the exact floor and state after every tick. Real hardware would call `step()` from a timer. | Time is quantised: one floor per tick, doors open for a whole number of ticks. |
| Explicit `ElevatorState` enum with transitions in one class | State machine | Illegal combinations (moving with doors open) cannot be represented; the transition table above maps one-to-one to the code. | With only four states, an enum plus branches is used rather than one class per state; a State-pattern class hierarchy would pay off once states carry distinct behaviour (maintenance, fire mode). |
| Travel direction stored separately from state | - | While the doors are open the car must remember which way it was sweeping, otherwise LOOK degenerates into "nearest stop first" and can starve far floors. | One more field to keep consistent; it is reset to `NONE` only when the car goes idle. |
| Stops kept in a set, order derived by LOOK | - | Duplicate requests collapse naturally and the serving order is decided at movement time, when the latest information is available. | Choosing the next direction scans the set, O(stops), which is bounded by the number of floors. |
| Dispatch behind `DispatchStrategy` | Strategy | Nearest-car, least-loaded, zoning or time-of-day rules can be swapped without changing the controller or the cars. | The strategy sees `Elevator` objects, so it is coupled to their read API (`floor`, `stops`, `travel_cost`). |
| `travel_cost` models the LOOK sweep, not plain distance | - | A car two floors away but moving in the opposite direction is not actually near. The test `test_nearest_car_accounts_for_a_car_moving_away` covers this. | The estimate counts floors only and ignores door-open time at intermediate stops. |
| Hall call assigned immediately and never re-assigned | - | Simple and predictable; `request_pickup` can return the car id. | A later, better-placed car cannot take over the call. |
| Controller as the only entry point | Facade | Validation lives in one place and callers never hold mutable `Elevator` objects; they get frozen `ElevatorStatus` snapshots. | A thin layer of delegation methods. |

## Complexity

`E` is the number of elevators, `F` the number of floors (a car has at most `F` pending stops).

| Operation | Time | Notes |
| --- | --- | --- |
| `request_pickup` | O(E * F) | One `travel_cost` per car; each scans that car's stops for the turn-around floor. |
| `select_floor` | O(1) | Set insertion. |
| `Elevator.step` | O(1) while moving, O(F) when choosing a direction | Direction is chosen only when leaving `IDLE` or closing doors. |
| `ElevatorController.step` | O(E) typical, O(E * F) worst case | |
| Space | O(E * F) | Pending stops. |

Starvation: under LOOK, a stop at distance `d` in a building with `F` floors is reached after at most about `2 * F` floor moves plus door time for intermediate stops, because the car reverses only when nothing remains ahead.

## Concurrency considerations

- The module is deliberately single-threaded: requests and `step()` are plain method calls, which is what makes the simulation reproducible (`test_simulation_is_deterministic`).
- In a live system, button presses arrive on other threads while a timer drives `step()`. Two safe designs:
  - an event queue: producers enqueue requests, and the single simulation thread drains the queue at the start of each tick (no locks around elevator state, and ordering stays deterministic for a given queue order);
  - a controller-level lock around `request_pickup`, `select_floor` and `step`.
- The first option is preferable because it keeps one writer for all elevator state and makes replaying a recorded request log possible for debugging.
- Each car's state is independent, so cars could be stepped in parallel, but the work per tick is far too small for that to pay off.

## How an interviewer extends this

| Follow-up | How the design accommodates it |
| --- | --- |
| Only pick up passengers travelling in the car's direction | Split the stop set into up-calls, down-calls and car-calls; `step` opens the doors for a hall call only when its direction matches, and `_start_moving` already holds the sweep logic. |
| Capacity limit | Track load on the car; a strategy skips full cars, and a full car ignores hall stops until someone exits. |
| Zoning or express elevators | A `DispatchStrategy` that filters cars by the floors they serve before applying nearest-car. |
| Peak-time behaviour (morning up-peak) | A strategy that parks idle cars at the lobby; idle parking is one extra `add_stop` when a car goes idle. |
| Maintenance or fire mode | Add states to `ElevatorState`; at that point move to one class per state so each mode owns its own `step`. |
| Re-balance calls when a car becomes free | Keep unserved hall calls in the controller and re-run the strategy each tick instead of assigning once. |
| Multiple buildings | One `ElevatorController` per building behind a registry; controllers share nothing. |

## Run the tests

From the repository root:

```bash
.venv/bin/pytest content/system-design/lld-machine-coding/elevator -q
```
