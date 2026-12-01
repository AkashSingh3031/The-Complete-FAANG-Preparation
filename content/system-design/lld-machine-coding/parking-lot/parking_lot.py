"""Multi-floor parking lot with pluggable spot allocation and hourly pricing.

The lot never reads the system clock directly: a ``Clock`` callable is
injected so that tests (and simulations) control time explicitly.
All money is expressed in integer minor units (paise / cents).
"""

from __future__ import annotations

import itertools
import threading
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import IntEnum
from typing import Callable, Iterable, Mapping

Clock = Callable[[], datetime]


class ParkingLotError(Exception):
    """Base class for every error raised by this module."""


class LotFullError(ParkingLotError):
    """Raised when no free spot can hold the arriving vehicle."""


class InvalidTicketError(ParkingLotError):
    """Raised when a ticket id is unknown or has already been used to exit."""


class VehicleAlreadyParkedError(ParkingLotError):
    """Raised when a vehicle that is already inside tries to enter again."""


class Size(IntEnum):
    """Size class shared by vehicles and spots; larger values need more room."""

    MOTORCYCLE = 1
    CAR = 2
    TRUCK = 3


@dataclass(frozen=True)
class Vehicle:
    """A vehicle identified by its licence plate."""

    plate: str
    size: Size


@dataclass(frozen=True)
class ParkingSpot:
    """A single spot. ``number`` is its distance rank from the floor entrance."""

    floor: int
    number: int
    size: Size

    @property
    def spot_id(self) -> str:
        """Human-readable identifier such as ``F0-S3``."""
        return f"F{self.floor}-S{self.number}"

    def fits(self, vehicle: Vehicle) -> bool:
        """A vehicle fits a spot of its own size or any larger size."""
        return self.size >= vehicle.size


@dataclass(frozen=True)
class Ticket:
    """Proof of entry handed to the driver."""

    ticket_id: str
    vehicle: Vehicle
    spot: ParkingSpot
    entry_time: datetime


@dataclass(frozen=True)
class Receipt:
    """Result of a successful exit."""

    ticket: Ticket
    exit_time: datetime
    billed_hours: int
    fee: int


class SpotAllocationStrategy(ABC):
    """Strategy interface: choose one spot among the currently free ones."""

    @abstractmethod
    def choose(
        self, vehicle: Vehicle, free_spots: Iterable[ParkingSpot]
    ) -> ParkingSpot | None:
        """Return the spot to use, or ``None`` when no free spot fits."""


class NearestSpotStrategy(SpotAllocationStrategy):
    """Pick the fitting spot on the lowest floor, closest to the entrance."""

    def choose(
        self, vehicle: Vehicle, free_spots: Iterable[ParkingSpot]
    ) -> ParkingSpot | None:
        candidates = (spot for spot in free_spots if spot.fits(vehicle))
        return min(candidates, key=lambda s: (s.floor, s.number), default=None)


class BestFitSpotStrategy(SpotAllocationStrategy):
    """Prefer the smallest fitting spot, breaking ties by nearness.

    This keeps large spots available for trucks at the cost of a longer walk.
    """

    def choose(
        self, vehicle: Vehicle, free_spots: Iterable[ParkingSpot]
    ) -> ParkingSpot | None:
        candidates = (spot for spot in free_spots if spot.fits(vehicle))
        return min(
            candidates, key=lambda s: (s.size, s.floor, s.number), default=None
        )


class PricingPolicy(ABC):
    """Strategy interface for computing the fee of a completed stay."""

    @abstractmethod
    def billed_hours(self, duration: timedelta) -> int:
        """Number of hours the driver is charged for."""

    @abstractmethod
    def fee(self, vehicle: Vehicle, duration: timedelta) -> int:
        """Fee in minor units for ``vehicle`` staying ``duration``."""


class HourlyPricing(PricingPolicy):
    """Charge a per-size hourly rate; every started hour is billed in full."""

    _HOUR_SECONDS = 3600

    def __init__(self, hourly_rates: Mapping[Size, int]) -> None:
        missing = [size.name for size in Size if size not in hourly_rates]
        if missing:
            raise ValueError(f"missing hourly rate for: {', '.join(missing)}")
        if any(rate < 0 for rate in hourly_rates.values()):
            raise ValueError("hourly rates must be non-negative")
        self._rates = dict(hourly_rates)

    def billed_hours(self, duration: timedelta) -> int:
        if duration < timedelta(0):
            raise ValueError("duration cannot be negative")
        # Integer arithmetic on whole microseconds avoids float rounding.
        micros = duration // timedelta(microseconds=1)
        hour_micros = self._HOUR_SECONDS * 1_000_000
        return max(1, -(-micros // hour_micros))

    def fee(self, vehicle: Vehicle, duration: timedelta) -> int:
        return self.billed_hours(duration) * self._rates[vehicle.size]


class ParkingLot:
    """Facade that issues tickets on entry and receipts on exit."""

    def __init__(
        self,
        spots: Iterable[ParkingSpot],
        pricing: PricingPolicy,
        clock: Clock,
        strategy: SpotAllocationStrategy | None = None,
    ) -> None:
        self._free: dict[str, ParkingSpot] = {}
        for spot in spots:
            if spot.spot_id in self._free:
                raise ValueError(f"duplicate spot {spot.spot_id}")
            self._free[spot.spot_id] = spot
        if not self._free:
            raise ValueError("a parking lot needs at least one spot")
        self._capacity = len(self._free)
        self._pricing = pricing
        self._clock = clock
        self._strategy = strategy or NearestSpotStrategy()
        self._active: dict[str, Ticket] = {}
        self._parked_plates: set[str] = set()
        self._ticket_numbers = itertools.count(1)
        self._lock = threading.Lock()

    @classmethod
    def with_layout(
        cls,
        layout: Iterable[Mapping[Size, int]],
        pricing: PricingPolicy,
        clock: Clock,
        strategy: SpotAllocationStrategy | None = None,
    ) -> "ParkingLot":
        """Build a lot from per-floor spot counts.

        ``layout[i]`` maps a size to the number of spots of that size on floor
        ``i``. Within a floor, smaller spots are numbered nearer the entrance.
        """
        spots: list[ParkingSpot] = []
        for floor, counts in enumerate(layout):
            number = 0
            for size in sorted(counts):
                if counts[size] < 0:
                    raise ValueError("spot counts must be non-negative")
                for _ in range(counts[size]):
                    spots.append(ParkingSpot(floor, number, size))
                    number += 1
        return cls(spots, pricing, clock, strategy)

    @property
    def capacity(self) -> int:
        """Total number of spots in the lot."""
        return self._capacity

    def set_strategy(self, strategy: SpotAllocationStrategy) -> None:
        """Swap the allocation strategy at runtime."""
        with self._lock:
            self._strategy = strategy

    def available_spots(self, size: Size | None = None) -> int:
        """Count free spots, optionally restricted to an exact spot size."""
        with self._lock:
            if size is None:
                return len(self._free)
            return sum(1 for spot in self._free.values() if spot.size == size)

    def is_full_for(self, vehicle: Vehicle) -> bool:
        """True when no free spot can hold ``vehicle``."""
        with self._lock:
            return not any(spot.fits(vehicle) for spot in self._free.values())

    def park(self, vehicle: Vehicle) -> Ticket:
        """Allocate a spot and issue a ticket.

        Raises:
            VehicleAlreadyParkedError: the plate is already inside the lot.
            LotFullError: no free spot fits the vehicle.
        """
        with self._lock:
            if vehicle.plate in self._parked_plates:
                raise VehicleAlreadyParkedError(
                    f"vehicle {vehicle.plate} is already parked"
                )
            spot = self._strategy.choose(vehicle, self._free.values())
            if spot is None:
                raise LotFullError(f"no free spot for a {vehicle.size.name}")
            if spot.spot_id not in self._free or not spot.fits(vehicle):
                raise ParkingLotError(
                    f"strategy returned unusable spot {spot.spot_id}"
                )
            del self._free[spot.spot_id]
            ticket = Ticket(
                ticket_id=f"T{next(self._ticket_numbers):06d}",
                vehicle=vehicle,
                spot=spot,
                entry_time=self._clock(),
            )
            self._active[ticket.ticket_id] = ticket
            self._parked_plates.add(vehicle.plate)
            return ticket

    def exit(self, ticket_id: str) -> Receipt:
        """Free the spot behind ``ticket_id`` and return the priced receipt.

        Raises:
            InvalidTicketError: the ticket is unknown or was already used.
        """
        with self._lock:
            ticket = self._active.get(ticket_id)
            if ticket is None:
                raise InvalidTicketError(f"unknown or used ticket {ticket_id!r}")
            exit_time = self._clock()
            duration = exit_time - ticket.entry_time
            if duration < timedelta(0):
                raise ParkingLotError("clock moved backwards during the stay")
            receipt = Receipt(
                ticket=ticket,
                exit_time=exit_time,
                billed_hours=self._pricing.billed_hours(duration),
                fee=self._pricing.fee(ticket.vehicle, duration),
            )
            del self._active[ticket_id]
            self._parked_plates.discard(ticket.vehicle.plate)
            self._free[ticket.spot.spot_id] = ticket.spot
            return receipt
