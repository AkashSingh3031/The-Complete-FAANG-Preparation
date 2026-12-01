# Low-Level Design (LLD) & Machine Coding

Object-oriented design, SOLID principles, design patterns and concurrency primitives, practised through machine-coding exercises. Every design below ships with a write-up, a runnable Python 3.11 implementation that uses only the standard library, and a pytest suite.

## The designs

| Design | Level | Patterns and ideas demonstrated | Code | Tests |
| --- | --- | --- | --- | --- |
| [LRU Cache](lru-cache/README.md) | Beginner | Hash map + hand-written doubly linked list, sentinel nodes, Decorator for thread safety | [lru_cache.py](lru-cache/lru_cache.py) | [test_lru_cache.py](lru-cache/test_lru_cache.py) |
| [Parking Lot](parking-lot/README.md) | Beginner | Strategy (spot allocation and pricing), Facade, injected clock, value objects | [parking_lot.py](parking-lot/parking_lot.py) | [test_parking_lot.py](parking-lot/test_parking_lot.py) |
| [Rate Limiter](rate-limiter/README.md) | Intermediate | Strategy (token bucket, fixed window, sliding window log), Template Method, injected clock, locking | [rate_limiter.py](rate-limiter/rate_limiter.py) | [test_rate_limiter.py](rate-limiter/test_rate_limiter.py) |
| [Splitwise](splitwise/README.md) | Intermediate | Strategy (equal, exact, percentage splits), exact integer money, greedy debt simplification with heaps | [splitwise.py](splitwise/splitwise.py) | [test_splitwise.py](splitwise/test_splitwise.py) |
| [Elevator System](elevator/README.md) | Experienced | State machine, Strategy (dispatch), Facade, LOOK scheduling, deterministic tick simulation | [elevator.py](elevator/elevator.py) | [test_elevator.py](elevator/test_elevator.py) |

Suggested order: follow the table top to bottom. The first two build fluency with entities and one pattern; the middle two add algorithms, exact arithmetic and locking; the last combines a state machine, scheduling and simulation.

## How a machine-coding round is evaluated

A machine-coding round gives you a loosely specified problem and 60 to 90 minutes to produce working code. Interviewers generally look at the following, roughly in this order of importance.

| Criterion | What a strong submission shows |
| --- | --- |
| It runs | The core flows execute end to end and are demonstrated by tests or a driver. Working code for a smaller scope beats an ambitious design that does not run. |
| Requirements handling | Scope is clarified at the start; what is out of scope is said out loud; assumptions are stated instead of silently made. |
| Modelling | Entities have one clear responsibility each, names match the domain, and invariants live in one place (for example, "shares sum to the amount"). |
| Extensibility | The parts most likely to change sit behind an interface (an allocation rule, a split type, a dispatch rule). Patterns are used because a requirement needs them, not for decoration. |
| Correctness and edge cases | Invalid input fails with a specific error; boundaries are handled (empty, full, capacity one, exactly-at-the-limit). |
| Testability | Time, randomness and I/O are injected so behaviour is deterministic. Tests cover failure cases as well as the happy path. |
| Concurrency awareness | You can point at the read-modify-write sections and say how they are protected, even if the round does not require threads. |
| Code quality | Small functions, type hints, no dead code, no debugging prints, consistent naming. |
| Communication | You explain trade-offs as you make them and can describe how the design absorbs a follow-up requirement. |

Common reasons submissions fail: nothing runs at the end, one class does everything, money stored in floats, the wall clock read directly inside business logic, shared state mutated without a lock, and time spent on a framework or a user interface nobody asked for.

## A 60 to 90 minute time plan

The left column is for a 60-minute round, the right for 90 minutes.

| Phase | 60 min | 90 min | What to do |
| --- | --- | --- | --- |
| Clarify | 0-5 | 0-8 | Restate the problem. List functional requirements and what is explicitly out of scope. Agree on the core flows that must work. |
| Model | 5-12 | 8-18 | Name the entities and their relationships. Mark the one or two points of variation that deserve an interface. Sketch the public API. |
| Core path | 12-35 | 18-50 | Implement the main flow end to end with the simplest strategy. Run it as soon as something can run. |
| Rules and errors | 35-47 | 50-68 | Add validation, error types, the second strategy or algorithm, and boundary handling. |
| Tests | 47-55 | 68-80 | Write tests for the happy path, each failure case and the boundaries. Inject the clock. Fix what the tests find. |
| Review and extend | 55-60 | 80-90 | Remove dead code, check names, state the complexity, and walk through how one likely follow-up fits the design. |

Two habits help with the clock: write a first test early in the core phase so there is always something running, and keep a short list of deferred items so nothing promised in the clarification phase is forgotten.

## What each write-up contains

Each design folder has the same structure so the designs are easy to compare:

1. Requirements, split into functional and explicitly out of scope.
2. Core entities.
3. A Mermaid class diagram.
4. A Mermaid sequence or state diagram of the main flow.
5. Key design decisions, each with the pattern used and the trade-off behind it.
6. Complexity of the main operations.
7. Concurrency considerations.
8. Likely interviewer follow-ups and how the design accommodates each.
9. The command to run that design's tests.

## Run all tests

From the repository root, with the project virtual environment (Python 3.11 and pytest):

```bash
.venv/bin/pytest content/system-design/lld-machine-coding -q
```

To run a single design, pass its folder, for example:

```bash
.venv/bin/pytest content/system-design/lld-machine-coding/elevator -q
```

Each test file adds its own folder to `sys.path`, so no package installation or `__init__.py` files are needed and all five suites can be collected in one run.
