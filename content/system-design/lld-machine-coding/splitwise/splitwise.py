"""Expense sharing (Splitwise-style) with exact integer money arithmetic.

Every amount is an ``int`` number of minor units (paise / cents). Percentages
are converted with ``fractions.Fraction`` so no binary float ever touches
money. A positive net balance means the user is owed money; a negative one
means the user owes money. Net balances always sum to zero.
"""

from __future__ import annotations

import heapq
from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from typing import Mapping, Sequence

Percent = int | str | Decimal | Fraction


class SplitwiseError(Exception):
    """Base class for every error raised by this module."""


class UnknownUserError(SplitwiseError):
    """Raised when an operation references a user that was never added."""


class UnknownGroupError(SplitwiseError):
    """Raised when an operation references a group that does not exist."""


class InvalidSplitError(SplitwiseError):
    """Raised when a split does not add up to the expense amount."""


class Split(ABC):
    """Strategy interface: turn an expense amount into per-user shares."""

    @abstractmethod
    def shares(self, amount: int) -> dict[str, int]:
        """Return each participant's share; the shares sum to ``amount``."""


class EqualSplit(Split):
    """Divide evenly; leftover minor units go to the earliest participants."""

    def __init__(self, participants: Sequence[str]) -> None:
        if not participants:
            raise InvalidSplitError("an equal split needs at least one participant")
        if len(set(participants)) != len(participants):
            raise InvalidSplitError("participants must be unique")
        self._participants = list(participants)

    def shares(self, amount: int) -> dict[str, int]:
        base, remainder = divmod(amount, len(self._participants))
        return {
            user: base + (1 if index < remainder else 0)
            for index, user in enumerate(self._participants)
        }


class ExactSplit(Split):
    """Each participant owes an explicitly stated amount."""

    def __init__(self, amounts: Mapping[str, int]) -> None:
        if not amounts:
            raise InvalidSplitError("an exact split needs at least one participant")
        for user, share in amounts.items():
            if isinstance(share, bool) or not isinstance(share, int):
                raise InvalidSplitError(
                    f"share for {user} must be an int of minor units"
                )
            if share < 0:
                raise InvalidSplitError(f"share for {user} cannot be negative")
        self._amounts = dict(amounts)

    def shares(self, amount: int) -> dict[str, int]:
        total = sum(self._amounts.values())
        if total != amount:
            raise InvalidSplitError(
                f"exact shares sum to {total}, expected {amount}"
            )
        return dict(self._amounts)


class PercentSplit(Split):
    """Each participant owes a percentage; percentages must total exactly 100.

    Percentages may be ``int``, ``Decimal``, ``Fraction`` or numeric strings
    such as ``"33.5"``. Floats are rejected because they cannot represent
    most decimal percentages exactly.
    """

    def __init__(self, percentages: Mapping[str, Percent]) -> None:
        if not percentages:
            raise InvalidSplitError(
                "a percent split needs at least one participant"
            )
        self._percentages: dict[str, Fraction] = {}
        for user, percent in percentages.items():
            if isinstance(percent, (float, bool)):
                raise InvalidSplitError(
                    "percentages must be int, str, Decimal or Fraction"
                )
            try:
                value = Fraction(percent)
            except (ValueError, ZeroDivisionError) as exc:
                raise InvalidSplitError(
                    f"invalid percentage {percent!r} for {user}"
                ) from exc
            if value < 0:
                raise InvalidSplitError(f"percentage for {user} cannot be negative")
            self._percentages[user] = value
        total = sum(self._percentages.values())
        if total != 100:
            raise InvalidSplitError(f"percentages sum to {total}, expected 100")

    def shares(self, amount: int) -> dict[str, int]:
        exact = {
            user: Fraction(amount) * percent / 100
            for user, percent in self._percentages.items()
        }
        result = {user: value.numerator // value.denominator for user, value in exact.items()}
        leftover = amount - sum(result.values())
        # Largest-remainder method: hand out the leftover minor units to the
        # users whose exact share was truncated the most (stable on ties).
        by_remainder = sorted(
            exact, key=lambda user: exact[user] - result[user], reverse=True
        )
        for user in by_remainder[:leftover]:
            result[user] += 1
        return result


@dataclass(frozen=True)
class Expense:
    """A recorded expense with its resolved per-user shares."""

    expense_id: int
    description: str
    paid_by: str
    amount: int
    shares: Mapping[str, int]
    group: str | None = None


@dataclass(frozen=True)
class Settlement:
    """A payment of ``amount`` minor units from ``payer`` to ``payee``."""

    payer: str
    payee: str
    amount: int


class Splitwise:
    """Ledger of users, optional groups, expenses and settlements."""

    def __init__(self) -> None:
        self._users: dict[str, str] = {}
        self._groups: dict[str, set[str]] = {}
        self._expenses: list[Expense] = []
        self._net: dict[str, int] = {}
        self._group_net: dict[str, dict[str, int]] = {}

    # ----------------------------------------------------------------- users
    def add_user(self, user_id: str, name: str | None = None) -> None:
        """Register a user. Ids are unique."""
        if not user_id:
            raise SplitwiseError("user id cannot be empty")
        if user_id in self._users:
            raise SplitwiseError(f"user {user_id} already exists")
        self._users[user_id] = name or user_id
        self._net[user_id] = 0

    def create_group(self, group_id: str, members: Sequence[str]) -> None:
        """Create a group of existing users."""
        if group_id in self._groups:
            raise SplitwiseError(f"group {group_id} already exists")
        if not members:
            raise SplitwiseError("a group needs at least one member")
        for member in members:
            self._require_user(member)
        self._groups[group_id] = set(members)
        self._group_net[group_id] = {member: 0 for member in members}

    # -------------------------------------------------------------- expenses
    def add_expense(
        self,
        paid_by: str,
        amount: int,
        split: Split,
        description: str = "",
        group: str | None = None,
    ) -> Expense:
        """Record an expense and update balances atomically.

        Validation happens before any state changes, so a rejected expense
        leaves the ledger untouched.
        """
        if isinstance(amount, bool) or not isinstance(amount, int):
            raise SplitwiseError("amount must be an int number of minor units")
        if amount <= 0:
            raise SplitwiseError("amount must be positive")
        self._require_user(paid_by)
        shares = split.shares(amount)
        if sum(shares.values()) != amount or any(s < 0 for s in shares.values()):
            raise InvalidSplitError("split shares do not add up to the amount")
        involved = set(shares) | {paid_by}
        for user in involved:
            self._require_user(user)
        if group is not None:
            members = self._require_group(group)
            outsiders = sorted(involved - members)
            if outsiders:
                raise SplitwiseError(
                    f"not members of group {group}: {', '.join(outsiders)}"
                )

        expense = Expense(
            expense_id=len(self._expenses) + 1,
            description=description,
            paid_by=paid_by,
            amount=amount,
            shares=dict(shares),
            group=group,
        )
        self._expenses.append(expense)
        ledgers = [self._net]
        if group is not None:
            ledgers.append(self._group_net[group])
        for ledger in ledgers:
            ledger[paid_by] += amount
            for user, share in shares.items():
                ledger[user] -= share
        return expense

    def settle(
        self, payer: str, payee: str, amount: int, group: str | None = None
    ) -> Settlement:
        """Record a cash payment from ``payer`` to ``payee``."""
        if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
            raise SplitwiseError("settlement amount must be a positive int")
        self._require_user(payer)
        self._require_user(payee)
        if payer == payee:
            raise SplitwiseError("payer and payee must differ")
        ledgers = [self._net]
        if group is not None:
            members = self._require_group(group)
            if payer not in members or payee not in members:
                raise SplitwiseError(f"both users must belong to group {group}")
            ledgers.append(self._group_net[group])
        for ledger in ledgers:
            ledger[payer] += amount
            ledger[payee] -= amount
        return Settlement(payer, payee, amount)

    # --------------------------------------------------------------- queries
    @property
    def expenses(self) -> tuple[Expense, ...]:
        """All recorded expenses in insertion order."""
        return tuple(self._expenses)

    def balances(self, group: str | None = None) -> dict[str, int]:
        """Net balance per user (positive: is owed, negative: owes)."""
        if group is None:
            return dict(self._net)
        self._require_group(group)
        return dict(self._group_net[group])

    def balance_of(self, user_id: str) -> int:
        """Overall net balance of one user."""
        self._require_user(user_id)
        return self._net[user_id]

    def simplify_debts(self, group: str | None = None) -> list[Settlement]:
        """Suggest settlements that zero out every balance.

        Greedy matching: repeatedly pair the largest debtor with the largest
        creditor and settle the smaller of the two amounts. Each step clears
        at least one person, so at most ``n - 1`` settlements are produced
        for ``n`` people with non-zero balances. The ledger is not modified;
        apply the result with :meth:`settle` if the payments really happen.
        """
        net = self.balances(group)
        # Max-heaps via negated amounts; the user id makes ties deterministic.
        creditors = [(-amount, user) for user, amount in net.items() if amount > 0]
        debtors = [(amount, user) for user, amount in net.items() if amount < 0]
        heapq.heapify(creditors)
        heapq.heapify(debtors)

        settlements: list[Settlement] = []
        while creditors and debtors:
            neg_credit, creditor = heapq.heappop(creditors)
            neg_debt, debtor = heapq.heappop(debtors)
            credit, debt = -neg_credit, -neg_debt
            paid = min(credit, debt)
            settlements.append(Settlement(debtor, creditor, paid))
            if credit > paid:
                heapq.heappush(creditors, (-(credit - paid), creditor))
            if debt > paid:
                heapq.heappush(debtors, (-(debt - paid), debtor))
        return settlements

    # --------------------------------------------------------------- helpers
    def _require_user(self, user_id: str) -> None:
        if user_id not in self._users:
            raise UnknownUserError(f"unknown user {user_id!r}")

    def _require_group(self, group_id: str) -> set[str]:
        try:
            return self._groups[group_id]
        except KeyError:
            raise UnknownGroupError(f"unknown group {group_id!r}") from None
