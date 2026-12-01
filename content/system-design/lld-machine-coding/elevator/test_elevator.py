"""Tests for the elevator controller. Time advances only through step()."""

import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

from elevator import (  # noqa: E402
    Direction,
    DispatchStrategy,
    Elevator,
    ElevatorController,
    ElevatorError,
    ElevatorState,
    InvalidFloorError,
    InvalidRequestError,
    LeastLoadedStrategy,
)


def steps(controller: ElevatorController, count: int) -> None:
    for _ in range(count):
        controller.step()


def test_single_pickup_moves_one_floor_per_tick() -> None:
    controller = ElevatorController(num_floors=10, num_elevators=1)
    assert controller.request_pickup(5, Direction.UP) == 0
    for expected_floor in (1, 2, 3, 4):
        controller.step()
        status = controller.status()[0]
        assert (status.floor, status.state) == (expected_floor, ElevatorState.MOVING_UP)
    controller.step()
    status = controller.status()[0]
    assert (status.floor, status.state) == (5, ElevatorState.DOORS_OPEN)
    assert status.stops == ()
    controller.step()
    assert controller.status()[0].state is ElevatorState.IDLE
    assert controller.all_idle()
    assert controller.ticks == 6


def test_state_machine_transitions_through_a_round_trip() -> None:
    controller = ElevatorController(num_floors=5, num_elevators=1)
    trace = [(0, ElevatorState.IDLE, Direction.NONE)]

    def record() -> None:
        status = controller.status()[0]
        trace.append((status.floor, status.state, status.direction))

    controller.select_floor(0, 2)
    for _ in range(2):
        controller.step()
        record()
    controller.select_floor(0, 0)  # pressed while the doors are open at 2
    for _ in range(4):
        controller.step()
        record()

    assert trace == [
        (0, ElevatorState.IDLE, Direction.NONE),
        (1, ElevatorState.MOVING_UP, Direction.UP),
        (2, ElevatorState.DOORS_OPEN, Direction.UP),
        (2, ElevatorState.MOVING_DOWN, Direction.DOWN),
        (1, ElevatorState.MOVING_DOWN, Direction.DOWN),
        (0, ElevatorState.DOORS_OPEN, Direction.DOWN),
        (0, ElevatorState.IDLE, Direction.NONE),
    ]


def test_look_serves_stops_ahead_before_reversing() -> None:
    controller = ElevatorController(num_floors=10, num_elevators=1)
    controller.select_floor(0, 5)
    steps(controller, 2)  # car is at floor 2, moving up
    controller.select_floor(0, 1)  # behind the car
    controller.select_floor(0, 4)  # ahead of the car
    controller.run_until_idle()
    assert controller.served_floors(0) == (4, 5, 1)


def test_idle_car_with_stops_on_both_sides_starts_with_nearer_side() -> None:
    controller = ElevatorController(10, 1, start_floors=[5])
    for floor in (8, 2, 6):
        controller.select_floor(0, floor)
    controller.run_until_idle()
    assert controller.served_floors(0) == (6, 8, 2)

    controller = ElevatorController(10, 1, start_floors=[5])
    for floor in (9, 4):
        controller.select_floor(0, floor)
    controller.run_until_idle()
    assert controller.served_floors(0) == (4, 9)


def test_nearest_car_dispatch_and_tie_break() -> None:
    controller = ElevatorController(10, 2, start_floors=[0, 9])
    assert controller.request_pickup(7, Direction.DOWN) == 1
    assert controller.request_pickup(2, Direction.UP) == 0

    tie = ElevatorController(10, 2, start_floors=[0, 8])
    assert tie.request_pickup(4, Direction.UP) == 0


def test_nearest_car_accounts_for_a_car_moving_away() -> None:
    controller = ElevatorController(10, 2, start_floors=[0, 6])
    controller.select_floor(0, 9)
    steps(controller, 3)  # car 0 is at floor 3 heading up to 9
    car0, car1 = controller.status()
    assert (car0.floor, car0.state) == (3, ElevatorState.MOVING_UP)
    assert car1.state is ElevatorState.IDLE
    # Car 0 is physically closer to floor 1 (2 floors vs 5) but must first
    # finish its sweep to floor 9, so car 1 gets the call.
    assert controller.request_pickup(1, Direction.UP) == 1
    # A call ahead of car 0 in its direction of travel still goes to car 0.
    assert controller.request_pickup(4, Direction.UP) == 0


def test_travel_cost_under_look() -> None:
    car = Elevator(0, num_floors=10, start_floor=5)
    assert car.travel_cost(5) == 0
    assert car.travel_cost(1) == 4
    car.add_stop(8)
    car.step()  # at 6, moving up
    assert car.travel_cost(7) == 1
    assert car.travel_cost(2) == (8 - 6) + (8 - 2)


def test_dispatch_strategy_is_pluggable() -> None:
    class LastCar(DispatchStrategy):
        def choose(self, elevators, floor, direction):
            return elevators[-1]

    controller = ElevatorController(10, 3, strategy=LastCar())
    assert controller.request_pickup(1, Direction.UP) == 2

    controller = ElevatorController(10, 2, start_floors=[0, 9])
    for floor in (1, 2, 3):
        controller.select_floor(0, floor)
    assert controller.request_pickup(4, Direction.UP) == 0  # nearest car
    controller.set_strategy(LeastLoadedStrategy())
    assert controller.request_pickup(5, Direction.UP) == 1  # emptier car


def test_pickup_at_current_floor_opens_doors_immediately() -> None:
    controller = ElevatorController(10, 1, start_floors=[3], door_open_ticks=3)
    assert controller.request_pickup(3, Direction.UP) == 0
    assert controller.status()[0].state is ElevatorState.DOORS_OPEN
    controller.request_pickup(3, Direction.DOWN)  # no-op while already open
    steps(controller, 2)
    assert controller.status()[0].state is ElevatorState.DOORS_OPEN
    controller.step()
    assert controller.status()[0].state is ElevatorState.IDLE
    assert controller.served_floors(0) == (3,)


def test_full_passenger_trip() -> None:
    controller = ElevatorController(10, 1)
    car = controller.request_pickup(3, Direction.UP)
    steps(controller, 3)
    assert controller.status()[car].state is ElevatorState.DOORS_OPEN
    controller.select_floor(car, 7)
    assert controller.run_until_idle() == 6
    assert controller.served_floors(car) == (3, 7)
    assert controller.status()[car].floor == 7
    assert controller.ticks == 9


@pytest.mark.parametrize("floor", [-1, 10, 99, 2.5, "3", None, True])
def test_invalid_floors_are_rejected(floor: object) -> None:
    controller = ElevatorController(10, 2)
    with pytest.raises(InvalidFloorError):
        controller.request_pickup(floor, Direction.UP)  # type: ignore[arg-type]
    with pytest.raises(InvalidFloorError):
        controller.select_floor(0, floor)  # type: ignore[arg-type]
    assert controller.all_idle()


def test_impossible_requests_are_rejected() -> None:
    controller = ElevatorController(10, 2)
    with pytest.raises(InvalidRequestError):
        controller.request_pickup(9, Direction.UP)
    with pytest.raises(InvalidRequestError):
        controller.request_pickup(0, Direction.DOWN)
    with pytest.raises(InvalidRequestError):
        controller.request_pickup(4, Direction.NONE)
    for bad_id in (-1, 2, "0"):
        with pytest.raises(InvalidRequestError):
            controller.select_floor(bad_id, 3)  # type: ignore[arg-type]
    assert controller.all_idle()


def test_invalid_construction_is_rejected() -> None:
    with pytest.raises(ValueError):
        ElevatorController(num_floors=1, num_elevators=1)
    with pytest.raises(ValueError):
        ElevatorController(num_floors=10, num_elevators=0)
    with pytest.raises(ValueError):
        ElevatorController(10, 2, start_floors=[0])
    with pytest.raises(ValueError):
        ElevatorController(10, 1, door_open_ticks=0)
    with pytest.raises(InvalidFloorError):
        ElevatorController(10, 1, start_floors=[10])


def test_run_until_idle_respects_tick_budget() -> None:
    controller = ElevatorController(100, 1)
    controller.select_floor(0, 99)
    with pytest.raises(ElevatorError):
        controller.run_until_idle(max_ticks=10)
    assert controller.status()[0].floor == 10


def run_random_simulation(seed: int) -> tuple[list, ElevatorController, dict]:
    rng = random.Random(seed)
    floors, cars = 12, 3
    controller = ElevatorController(floors, cars, start_floors=[0, 6, 11])
    assigned: dict[int, set[int]] = {car: set() for car in range(cars)}
    trace = []
    for _ in range(60):
        if rng.random() < 0.5:
            floor = rng.randrange(floors)
            direction = Direction.UP if floor < floors - 1 else Direction.DOWN
            assigned[controller.request_pickup(floor, direction)].add(floor)
        if rng.random() < 0.3:
            car, floor = rng.randrange(cars), rng.randrange(floors)
            controller.select_floor(car, floor)
            assigned[car].add(floor)
        before = [status.floor for status in controller.status()]
        controller.step()
        after = controller.status()
        for old, status in zip(before, after):
            assert abs(status.floor - old) <= 1
            assert 0 <= status.floor < floors
        trace.append(after)
    controller.run_until_idle()
    return trace, controller, assigned


@pytest.mark.parametrize("seed", [1, 2, 3, 4, 5])
def test_every_request_is_eventually_served(seed: int) -> None:
    _, controller, assigned = run_random_simulation(seed)
    assert controller.all_idle()
    for car, floors in assigned.items():
        assert floors <= set(controller.served_floors(car))
        assert controller.status()[car].stops == ()


def test_simulation_is_deterministic() -> None:
    first_trace, first, _ = run_random_simulation(42)
    second_trace, second, _ = run_random_simulation(42)
    assert first_trace == second_trace
    assert first.status() == second.status()
    assert first.ticks == second.ticks
