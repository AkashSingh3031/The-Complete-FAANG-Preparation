"""Elevator controller for a single building, simulated in discrete ticks.

There are no threads and no sleeping: callers advance time by calling
``step()``. In one tick an elevator either moves exactly one floor, or keeps
its doors open, or closes them. Each car serves its stops with the LOOK
algorithm (keep travelling in the current direction while stops remain
ahead, then reverse), and a pluggable ``DispatchStrategy`` decides which car
answers a hall call.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Sequence


class ElevatorError(Exception):
    """Base class for every error raised by this module."""


class InvalidFloorError(ElevatorError):
    """Raised when a floor is outside the building."""


class InvalidRequestError(ElevatorError):
    """Raised for an unknown elevator or an impossible hall-call direction."""


class Direction(Enum):
    """Direction of travel, or of a hall call."""

    UP = 1
    DOWN = -1
    NONE = 0


class ElevatorState(Enum):
    """States of the per-car state machine."""

    IDLE = "IDLE"
    MOVING_UP = "MOVING_UP"
    MOVING_DOWN = "MOVING_DOWN"
    DOORS_OPEN = "DOORS_OPEN"


@dataclass(frozen=True)
class ElevatorStatus:
    """Immutable snapshot of one elevator, safe to hand to callers."""

    elevator_id: int
    floor: int
    state: ElevatorState
    direction: Direction
    stops: tuple[int, ...]


class Elevator:
    """One car: a state machine plus a set of pending stops."""

    def __init__(
        self, elevator_id: int, num_floors: int, start_floor: int = 0,
        door_open_ticks: int = 1,
    ) -> None:
        if num_floors < 2:
            raise ValueError("a building needs at least two floors")
        if door_open_ticks < 1:
            raise ValueError("door_open_ticks must be at least 1")
        self.elevator_id = elevator_id
        self._num_floors = num_floors
        self._validate_floor(start_floor)
        self._floor = start_floor
        self._state = ElevatorState.IDLE
        self._direction = Direction.NONE
        self._stops: set[int] = set()
        self._door_open_ticks = door_open_ticks
        self._door_ticks_left = 0
        self._served: list[int] = []

    # ------------------------------------------------------------ queries
    @property
    def floor(self) -> int:
        """Floor the car is currently at."""
        return self._floor

    @property
    def state(self) -> ElevatorState:
        """Current state of the state machine."""
        return self._state

    @property
    def direction(self) -> Direction:
        """Committed travel direction; retained while the doors are open."""
        return self._direction

    @property
    def stops(self) -> tuple[int, ...]:
        """Pending stops in ascending floor order."""
        return tuple(sorted(self._stops))

    @property
    def served_floors(self) -> tuple[int, ...]:
        """Floors where the doors have opened, in order."""
        return tuple(self._served)

    @property
    def is_idle(self) -> bool:
        """True when the car is parked with doors closed and nothing to do."""
        return self._state is ElevatorState.IDLE and not self._stops

    def status(self) -> ElevatorStatus:
        """Snapshot of the car."""
        return ElevatorStatus(
            self.elevator_id, self._floor, self._state, self._direction, self.stops
        )

    def travel_cost(self, floor: int) -> int:
        """Floors the car travels before reaching ``floor`` under LOOK.

        If the floor lies behind a moving car, the car first finishes its
        sweep to the farthest pending stop and then comes back.
        """
        self._validate_floor(floor)
        distance = abs(floor - self._floor)
        if self._direction is Direction.NONE or not self._stops:
            return distance
        if self._direction is Direction.UP:
            if floor >= self._floor:
                return distance
            turn = max(max(self._stops), self._floor)
        else:
            if floor <= self._floor:
                return distance
            turn = min(min(self._stops), self._floor)
        return abs(turn - self._floor) + abs(turn - floor)

    # ----------------------------------------------------------- commands
    def add_stop(self, floor: int) -> None:
        """Ask the car to stop at ``floor``.

        A stop at the current floor of a stationary car opens the doors at
        once; while the doors are already open there it is a no-op.
        """
        self._validate_floor(floor)
        if floor == self._floor and self._state is ElevatorState.DOORS_OPEN:
            return
        if floor == self._floor and self._state is ElevatorState.IDLE:
            self._open_doors()
            return
        self._stops.add(floor)

    def step(self) -> None:
        """Advance the car by one tick."""
        if self._state is ElevatorState.DOORS_OPEN:
            self._door_ticks_left -= 1
            if self._door_ticks_left == 0:
                self._close_doors()
            return
        if self._state is ElevatorState.IDLE:
            if not self._stops:
                return
            self._start_moving()
        self._floor += self._direction.value
        if self._floor in self._stops:
            self._stops.discard(self._floor)
            self._open_doors()

    # ------------------------------------------------------------ helpers
    def _validate_floor(self, floor: int) -> None:
        if isinstance(floor, bool) or not isinstance(floor, int):
            raise InvalidFloorError(f"floor must be an int, got {floor!r}")
        if not 0 <= floor < self._num_floors:
            raise InvalidFloorError(
                f"floor {floor} is outside 0..{self._num_floors - 1}"
            )

    def _open_doors(self) -> None:
        self._state = ElevatorState.DOORS_OPEN
        self._door_ticks_left = self._door_open_ticks
        self._served.append(self._floor)

    def _close_doors(self) -> None:
        if self._stops:
            self._start_moving()
        else:
            self._state = ElevatorState.IDLE
            self._direction = Direction.NONE

    def _start_moving(self) -> None:
        """LOOK: keep the current direction while stops remain ahead."""
        above = any(stop > self._floor for stop in self._stops)
        below = any(stop < self._floor for stop in self._stops)
        if self._direction is Direction.UP and above:
            direction = Direction.UP
        elif self._direction is Direction.DOWN and below:
            direction = Direction.DOWN
        elif self._direction is Direction.NONE and above and below:
            # Idle car with stops on both sides: serve the nearer side first.
            up_gap = min(s for s in self._stops if s > self._floor) - self._floor
            down_gap = self._floor - max(s for s in self._stops if s < self._floor)
            direction = Direction.UP if up_gap <= down_gap else Direction.DOWN
        else:
            direction = Direction.UP if above else Direction.DOWN
        self._direction = direction
        self._state = (
            ElevatorState.MOVING_UP
            if direction is Direction.UP
            else ElevatorState.MOVING_DOWN
        )


class DispatchStrategy(ABC):
    """Strategy interface: choose which car answers a hall call."""

    @abstractmethod
    def choose(
        self, elevators: Sequence[Elevator], floor: int, direction: Direction
    ) -> Elevator:
        """Return the elevator that should serve the call at ``floor``."""


class NearestCarStrategy(DispatchStrategy):
    """Pick the car with the lowest LOOK travel cost; ties go to the lowest id."""

    def choose(
        self, elevators: Sequence[Elevator], floor: int, direction: Direction
    ) -> Elevator:
        return min(elevators, key=lambda e: (e.travel_cost(floor), e.elevator_id))


class LeastLoadedStrategy(DispatchStrategy):
    """Pick the car with the fewest pending stops, then the nearest one."""

    def choose(
        self, elevators: Sequence[Elevator], floor: int, direction: Direction
    ) -> Elevator:
        return min(
            elevators,
            key=lambda e: (len(e.stops), e.travel_cost(floor), e.elevator_id),
        )


class ElevatorController:
    """Facade for one building: accepts requests and drives the simulation."""

    def __init__(
        self,
        num_floors: int,
        num_elevators: int,
        strategy: DispatchStrategy | None = None,
        start_floors: Sequence[int] | None = None,
        door_open_ticks: int = 1,
    ) -> None:
        if num_floors < 2:
            raise ValueError("a building needs at least two floors")
        if num_elevators < 1:
            raise ValueError("a building needs at least one elevator")
        if start_floors is None:
            start_floors = [0] * num_elevators
        if len(start_floors) != num_elevators:
            raise ValueError("start_floors must list one floor per elevator")
        self._num_floors = num_floors
        self._strategy = strategy or NearestCarStrategy()
        self._elevators = [
            Elevator(index, num_floors, start, door_open_ticks)
            for index, start in enumerate(start_floors)
        ]
        self._ticks = 0

    @property
    def num_floors(self) -> int:
        """Number of floors; valid floors are ``0 .. num_floors - 1``."""
        return self._num_floors

    @property
    def ticks(self) -> int:
        """Number of simulation ticks executed so far."""
        return self._ticks

    def set_strategy(self, strategy: DispatchStrategy) -> None:
        """Swap the dispatch strategy; already assigned calls are unaffected."""
        self._strategy = strategy

    def request_pickup(self, floor: int, direction: Direction) -> int:
        """Register a hall call and return the id of the assigned elevator.

        Raises:
            InvalidFloorError: ``floor`` is outside the building.
            InvalidRequestError: the direction is impossible from that floor.
        """
        self._validate_floor(floor)
        if direction not in (Direction.UP, Direction.DOWN):
            raise InvalidRequestError("a hall call must be UP or DOWN")
        if direction is Direction.UP and floor == self._num_floors - 1:
            raise InvalidRequestError("cannot go up from the top floor")
        if direction is Direction.DOWN and floor == 0:
            raise InvalidRequestError("cannot go down from the ground floor")
        elevator = self._strategy.choose(self._elevators, floor, direction)
        elevator.add_stop(floor)
        return elevator.elevator_id

    def select_floor(self, elevator_id: int, floor: int) -> None:
        """Register a car call: a passenger inside presses a floor button."""
        self._validate_floor(floor)
        self._elevator(elevator_id).add_stop(floor)

    def step(self) -> None:
        """Advance every elevator by one tick."""
        for elevator in self._elevators:
            elevator.step()
        self._ticks += 1

    def run_until_idle(self, max_ticks: int = 10_000) -> int:
        """Step until every car is idle; return the number of ticks taken."""
        taken = 0
        while not self.all_idle():
            if taken >= max_ticks:
                raise ElevatorError(f"not idle after {max_ticks} ticks")
            self.step()
            taken += 1
        return taken

    def all_idle(self) -> bool:
        """True when no car has pending work or open doors."""
        return all(elevator.is_idle for elevator in self._elevators)

    def status(self) -> list[ElevatorStatus]:
        """Snapshot of every elevator, ordered by id."""
        return [elevator.status() for elevator in self._elevators]

    def served_floors(self, elevator_id: int) -> tuple[int, ...]:
        """Floors where the given car has opened its doors, in order."""
        return self._elevator(elevator_id).served_floors

    def _elevator(self, elevator_id: int) -> Elevator:
        if (
            isinstance(elevator_id, bool)
            or not isinstance(elevator_id, int)
            or not 0 <= elevator_id < len(self._elevators)
        ):
            raise InvalidRequestError(f"unknown elevator {elevator_id!r}")
        return self._elevators[elevator_id]

    def _validate_floor(self, floor: int) -> None:
        if isinstance(floor, bool) or not isinstance(floor, int):
            raise InvalidFloorError(f"floor must be an int, got {floor!r}")
        if not 0 <= floor < self._num_floors:
            raise InvalidFloorError(
                f"floor {floor} is outside 0..{self._num_floors - 1}"
            )
