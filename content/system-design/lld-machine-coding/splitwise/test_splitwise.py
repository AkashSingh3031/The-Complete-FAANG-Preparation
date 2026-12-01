"""Tests for the Splitwise design. All amounts are integer minor units."""

import random
import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

from splitwise import (  # noqa: E402
    EqualSplit,
    ExactSplit,
    InvalidSplitError,
    PercentSplit,
    Settlement,
    Splitwise,
    SplitwiseError,
    UnknownGroupError,
    UnknownUserError,
)


@pytest.fixture
def app() -> Splitwise:
    ledger = Splitwise()
    for user in ("alice", "bob", "carol", "dave"):
        ledger.add_user(user)
    return ledger


def apply_settlements(
    balances: dict[str, int], settlements: list[Settlement]
) -> dict[str, int]:
    result = dict(balances)
    for s in settlements:
        result[s.payer] += s.amount
        result[s.payee] -= s.amount
    return result


def test_equal_split_updates_net_balances(app: Splitwise) -> None:
    app.add_expense("alice", 9000, EqualSplit(["alice", "bob", "carol"]), "dinner")
    assert app.balances() == {"alice": 6000, "bob": -3000, "carol": -3000, "dave": 0}
    assert sum(app.balances().values()) == 0


def test_equal_split_distributes_indivisible_remainder(app: Splitwise) -> None:
    expense = app.add_expense("alice", 100, EqualSplit(["alice", "bob", "carol"]))
    assert expense.shares == {"alice": 34, "bob": 33, "carol": 33}
    assert sum(expense.shares.values()) == 100
    assert app.balance_of("alice") == 66


def test_exact_split(app: Splitwise) -> None:
    app.add_expense("bob", 5000, ExactSplit({"alice": 1500, "carol": 3500}))
    assert app.balances() == {"alice": -1500, "bob": 5000, "carol": -3500, "dave": 0}


def test_exact_split_must_sum_to_amount(app: Splitwise) -> None:
    with pytest.raises(InvalidSplitError):
        app.add_expense("bob", 5000, ExactSplit({"alice": 1500, "carol": 3000}))
    # A rejected expense leaves no trace.
    assert app.expenses == ()
    assert all(balance == 0 for balance in app.balances().values())


def test_percent_split_with_decimal_percentages(app: Splitwise) -> None:
    split = PercentSplit({"alice": "12.5", "bob": Decimal("37.5"), "carol": 50})
    expense = app.add_expense("carol", 20000, split)
    assert expense.shares == {"alice": 2500, "bob": 7500, "carol": 10000}
    assert app.balance_of("carol") == 10000


def test_percent_split_rounding_never_loses_a_unit(app: Splitwise) -> None:
    third = Fraction(100, 3)
    split = PercentSplit({"alice": third, "bob": third, "carol": third})
    expense = app.add_expense("dave", 1000, split)
    assert sorted(expense.shares.values()) == [333, 333, 334]
    assert sum(expense.shares.values()) == 1000
    assert sum(app.balances().values()) == 0


@pytest.mark.parametrize(
    "percentages",
    [
        {"alice": 50, "bob": 49},
        {"alice": 60, "bob": 50},
        {"alice": 110, "bob": -10},
        {"alice": 50.0, "bob": 50.0},
        {"alice": "half", "bob": 50},
        {},
    ],
)
def test_invalid_percent_splits_are_rejected(percentages: dict) -> None:
    with pytest.raises(InvalidSplitError):
        PercentSplit(percentages)


def test_invalid_split_definitions_are_rejected() -> None:
    with pytest.raises(InvalidSplitError):
        EqualSplit([])
    with pytest.raises(InvalidSplitError):
        EqualSplit(["alice", "alice"])
    with pytest.raises(InvalidSplitError):
        ExactSplit({"alice": -1, "bob": 101})
    with pytest.raises(InvalidSplitError):
        ExactSplit({"alice": 10.5})


def test_float_and_non_positive_amounts_are_rejected(app: Splitwise) -> None:
    split = EqualSplit(["alice", "bob"])
    for bad in (10.5, 0, -100, True):
        with pytest.raises(SplitwiseError):
            app.add_expense("alice", bad, split)


def test_unknown_users_are_rejected(app: Splitwise) -> None:
    with pytest.raises(UnknownUserError):
        app.add_expense("zed", 100, EqualSplit(["alice"]))
    with pytest.raises(UnknownUserError):
        app.add_expense("alice", 100, EqualSplit(["alice", "zed"]))
    with pytest.raises(SplitwiseError):
        app.add_user("alice")
    assert app.expenses == ()


def test_group_expenses_are_tracked_per_group_and_overall(app: Splitwise) -> None:
    app.create_group("trip", ["alice", "bob", "carol"])
    app.add_expense("alice", 3000, EqualSplit(["alice", "bob", "carol"]), group="trip")
    app.add_expense("dave", 1000, EqualSplit(["dave", "alice"]))
    assert app.balances("trip") == {"alice": 2000, "bob": -1000, "carol": -1000}
    assert app.balances() == {"alice": 1500, "bob": -1000, "carol": -1000, "dave": 500}


def test_group_rejects_non_members_and_unknown_groups(app: Splitwise) -> None:
    app.create_group("trip", ["alice", "bob"])
    with pytest.raises(SplitwiseError):
        app.add_expense("alice", 300, EqualSplit(["alice", "dave"]), group="trip")
    with pytest.raises(UnknownGroupError):
        app.add_expense("alice", 300, EqualSplit(["alice", "bob"]), group="nope")
    with pytest.raises(UnknownGroupError):
        app.balances("nope")
    with pytest.raises(UnknownUserError):
        app.create_group("ghosts", ["zed"])


def test_simplify_debts_collapses_a_chain(app: Splitwise) -> None:
    # alice owes bob 1000, bob owes carol 1000 -> alice pays carol directly.
    app.add_expense("bob", 1000, ExactSplit({"alice": 1000}))
    app.add_expense("carol", 1000, ExactSplit({"bob": 1000}))
    assert app.simplify_debts() == [Settlement("alice", "carol", 1000)]


def test_simplify_debts_settles_every_balance(app: Splitwise) -> None:
    app.add_expense("alice", 10000, EqualSplit(["alice", "bob", "carol", "dave"]))
    app.add_expense("bob", 4000, ExactSplit({"carol": 1000, "dave": 3000}))
    app.add_expense("carol", 999, PercentSplit({"alice": 50, "dave": 50}))
    before = app.balances()
    settlements = app.simplify_debts()

    assert all(s.amount > 0 and s.payer != s.payee for s in settlements)
    # Only debtors pay and only creditors receive.
    assert all(before[s.payer] < 0 and before[s.payee] > 0 for s in settlements)
    assert all(v == 0 for v in apply_settlements(before, settlements).values())
    non_zero = sum(1 for v in before.values() if v != 0)
    assert len(settlements) <= non_zero - 1
    # simplify_debts is a pure query.
    assert app.balances() == before


def test_applying_suggested_settlements_clears_the_ledger(app: Splitwise) -> None:
    app.create_group("flat", ["alice", "bob", "carol"])
    app.add_expense("alice", 9001, EqualSplit(["alice", "bob", "carol"]), group="flat")
    app.add_expense("bob", 2500, ExactSplit({"carol": 2500}), group="flat")
    for s in app.simplify_debts("flat"):
        app.settle(s.payer, s.payee, s.amount, group="flat")
    assert all(v == 0 for v in app.balances("flat").values())
    assert all(v == 0 for v in app.balances().values())
    assert app.simplify_debts() == []


def test_simplify_debts_randomised_invariants() -> None:
    rng = random.Random(7)
    users = [f"u{i}" for i in range(8)]
    for _ in range(50):
        ledger = Splitwise()
        for user in users:
            ledger.add_user(user)
        for _ in range(rng.randint(1, 15)):
            participants = rng.sample(users, rng.randint(1, len(users)))
            ledger.add_expense(
                rng.choice(users), rng.randint(1, 100_000), EqualSplit(participants)
            )
        before = ledger.balances()
        assert sum(before.values()) == 0
        settlements = ledger.simplify_debts()
        assert all(v == 0 for v in apply_settlements(before, settlements).values())
        non_zero = sum(1 for v in before.values() if v != 0)
        assert len(settlements) <= max(0, non_zero - 1)


def test_settle_validates_input(app: Splitwise) -> None:
    with pytest.raises(SplitwiseError):
        app.settle("alice", "alice", 100)
    with pytest.raises(SplitwiseError):
        app.settle("alice", "bob", 0)
    with pytest.raises(UnknownUserError):
        app.settle("alice", "zed", 100)
    app.settle("bob", "alice", 250)
    assert app.balances() == {"alice": -250, "bob": 250, "carol": 0, "dave": 0}
