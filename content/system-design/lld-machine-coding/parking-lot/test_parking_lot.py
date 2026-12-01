"""Tests for the parking lot design. Time is driven by a fake clock."""

import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

from parking_lot import (  # noqa: E402
    BestFitSpotStrategy,
    HourlyPricing,
    InvalidTicketError,
    LotFullError,
    ParkingLot,
    ParkingLotError,
    ParkingSpot,
    Size,
    SpotAllocationStrategy,
    Vehicle,
    VehicleAlreadyParkedError,
)

RATES = {Size.MOTORCYCLE: 1000, Size.CAR: 2000, Size.TRUCK: 5000}


class FakeClock:
    """Manually advanced clock."""

    def __init__(self) -> None:
        self.now = datetime(2025, 1, 1, 9, 0, 0)

    def __call__(self) -> datetime:
        return self.now

    def advance(self, **kwargs: float) -> None:
        self.now += timedelta(**kwargs)


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def lot(clock: FakeClock) -> ParkingLot:
    # Two floors; each has 1 motorcycle, 2 car and 1 truck spot.
    floor = {Size.MOTORCYCLE: 1, Size.CAR: 2, Size.TRUCK: 1}
    return ParkingLot.with_layout([floor, floor], HourlyPricing(RATES), clock)


def car(plate: str) -> Vehicle:
    return Vehicle(plate, Size.CAR)


def test_layout_capacity_and_availability(lot: ParkingLot) -> None:
    assert lot.capacity == 8
    assert lot.available_spots() == 8
    assert lot.available_spots(Size.CAR) == 4
    assert lot.available_spots(Size.TRUCK) == 2


def test_nearest_strategy_fills_lowest_floor_and_number_first(
    lot: ParkingLot,
) -> None:
    first = lot.park(car("KA01"))
    second = lot.park(car("KA02"))
    assert (first.spot.floor, first.spot.number) == (0, 1)
    assert (second.spot.floor, second.spot.number) == (0, 2)
    # Floor 0 car spots are gone; nearest fitting spot is the floor-0 truck spot.
    third = lot.park(car("KA03"))
    assert (third.spot.floor, third.spot.size) == (0, Size.TRUCK)


def test_best_fit_strategy_preserves_larger_spots(clock: FakeClock) -> None:
    floor = {Size.MOTORCYCLE: 1, Size.CAR: 2, Size.TRUCK: 1}
    lot = ParkingLot.with_layout(
        [floor, floor], HourlyPricing(RATES), clock, BestFitSpotStrategy()
    )
    spots = [lot.park(car(f"KA{i}")).spot for i in range(4)]
    assert all(spot.size == Size.CAR for spot in spots)
    assert [spot.floor for spot in spots] == [0, 0, 1, 1]
    assert lot.available_spots(Size.TRUCK) == 2


def test_custom_strategy_is_pluggable(lot: ParkingLot) -> None:
    class FarthestSpot(SpotAllocationStrategy):
        def choose(self, vehicle, free_spots):
            fitting = [s for s in free_spots if s.fits(vehicle)]
            return max(fitting, key=lambda s: (s.floor, s.number), default=None)

    lot.set_strategy(FarthestSpot())
    ticket = lot.park(car("KA01"))
    assert (ticket.spot.floor, ticket.spot.size) == (1, Size.TRUCK)


def test_truck_never_gets_a_smaller_spot(lot: ParkingLot) -> None:
    truck_a = lot.park(Vehicle("TR1", Size.TRUCK))
    truck_b = lot.park(Vehicle("TR2", Size.TRUCK))
    assert truck_a.spot.size == truck_b.spot.size == Size.TRUCK
    assert lot.is_full_for(Vehicle("TR3", Size.TRUCK))
    with pytest.raises(LotFullError):
        lot.park(Vehicle("TR3", Size.TRUCK))
    # Smaller vehicles still fit.
    assert lot.park(Vehicle("MC1", Size.MOTORCYCLE)).spot.size == Size.MOTORCYCLE


def test_full_lot_raises_and_recovers_after_exit(clock: FakeClock) -> None:
    lot = ParkingLot([ParkingSpot(0, 0, Size.CAR)], HourlyPricing(RATES), clock)
    ticket = lot.park(car("KA01"))
    with pytest.raises(LotFullError):
        lot.park(car("KA02"))
    lot.exit(ticket.ticket_id)
    assert lot.park(car("KA02")).spot.spot_id == "F0-S0"


@pytest.mark.parametrize(
    ("minutes", "hours", "fee"),
    [(0, 1, 2000), (59, 1, 2000), (60, 1, 2000), (61, 2, 4000), (150, 3, 6000)],
)
def test_hourly_pricing_rounds_up_started_hours(
    lot: ParkingLot, clock: FakeClock, minutes: int, hours: int, fee: int
) -> None:
    ticket = lot.park(car("KA01"))
    clock.advance(minutes=minutes)
    receipt = lot.exit(ticket.ticket_id)
    assert receipt.billed_hours == hours
    assert receipt.fee == fee
    assert receipt.exit_time - ticket.entry_time == timedelta(minutes=minutes)


def test_fee_depends_on_vehicle_size_not_spot_size(
    lot: ParkingLot, clock: FakeClock
) -> None:
    bike = lot.park(Vehicle("MC1", Size.MOTORCYCLE))
    truck = lot.park(Vehicle("TR1", Size.TRUCK))
    clock.advance(hours=2)
    assert lot.exit(bike.ticket_id).fee == 2 * 1000
    assert lot.exit(truck.ticket_id).fee == 2 * 5000


def test_exit_frees_the_spot_for_reuse(lot: ParkingLot, clock: FakeClock) -> None:
    ticket = lot.park(car("KA01"))
    assert lot.available_spots() == 7
    clock.advance(minutes=5)
    lot.exit(ticket.ticket_id)
    assert lot.available_spots() == 8
    assert lot.park(car("KA02")).spot == ticket.spot


def test_unknown_ticket_is_rejected(lot: ParkingLot) -> None:
    with pytest.raises(InvalidTicketError):
        lot.exit("T999999")


def test_ticket_cannot_be_used_twice(lot: ParkingLot) -> None:
    ticket = lot.park(car("KA01"))
    lot.exit(ticket.ticket_id)
    with pytest.raises(InvalidTicketError):
        lot.exit(ticket.ticket_id)


def test_same_vehicle_cannot_park_twice(lot: ParkingLot) -> None:
    ticket = lot.park(car("KA01"))
    with pytest.raises(VehicleAlreadyParkedError):
        lot.park(car("KA01"))
    lot.exit(ticket.ticket_id)
    assert lot.park(car("KA01")).ticket_id != ticket.ticket_id


def test_invalid_configuration_is_rejected(clock: FakeClock) -> None:
    with pytest.raises(ValueError):
        HourlyPricing({Size.CAR: 2000})
    with pytest.raises(ValueError):
        ParkingLot([], HourlyPricing(RATES), clock)
    duplicate = [ParkingSpot(0, 0, Size.CAR), ParkingSpot(0, 0, Size.TRUCK)]
    with pytest.raises(ValueError):
        ParkingLot(duplicate, HourlyPricing(RATES), clock)


def test_clock_moving_backwards_is_reported(
    lot: ParkingLot, clock: FakeClock
) -> None:
    ticket = lot.park(car("KA01"))
    clock.advance(minutes=-10)
    with pytest.raises(ParkingLotError):
        lot.exit(ticket.ticket_id)
    # The failed exit must not have released the ticket.
    clock.advance(minutes=30)
    assert lot.exit(ticket.ticket_id).billed_hours == 1
