# Splitwise (Expense Sharing)

Level: intermediate. Patterns: Strategy (split types), value objects, greedy algorithm with heaps.

Code: [splitwise.py](splitwise.py) | Tests: [test_splitwise.py](test_splitwise.py) | Back to the [LLD index](../README.md)

## Requirements

### Functional

- Register users; optionally create groups of users.
- Add an expense paid by one user and split among participants in one of three ways:
  - equal: divided evenly,
  - exact: each participant's amount is given and must sum to the total,
  - percentage: each participant's percentage is given and must sum to exactly 100.
- An expense may belong to a group; then everyone involved must be a group member.
- Report net balances overall and per group (positive means "is owed", negative means "owes").
- `simplify_debts()` returns a small set of payments that settles every balance.
- Record a real payment with `settle()`.
- Money is never a binary float. Amounts are integer minor units (paise or cents); percentages are converted with `fractions.Fraction`.

### Out of scope

- Multiple payers for one expense, multiple currencies and exchange rates.
- Editing or deleting past expenses, comments, receipts, notifications.
- Authentication, persistence and a network API.
- A provably minimum number of settlements (that problem is NP-hard; see the design decisions).

## Core entities

| Entity | Responsibility |
| --- | --- |
| `Split` | Strategy that turns an amount into per-user shares. |
| `EqualSplit`, `ExactSplit`, `PercentSplit` | The three split rules, each validating its own input. |
| `Expense` | Immutable record: payer, amount, resolved shares, optional group. |
| `Settlement` | Immutable payment: payer, payee, amount. |
| `Splitwise` | Ledger: users, groups, expenses, running net balances. |

## Class diagram

```mermaid
classDiagram
    class Splitwise {
        +add_user(user_id, name)
        +create_group(group_id, members)
        +add_expense(paid_by, amount, split, description, group) Expense
        +settle(payer, payee, amount, group) Settlement
        +balances(group) dict
        +balance_of(user_id) int
        +simplify_debts(group) list
    }
    class Split {
        <<interface>>
        +shares(amount) dict
    }
    class EqualSplit
    class ExactSplit
    class PercentSplit
    class Expense {
        +expense_id int
        +paid_by str
        +amount int
        +shares dict
        +group str
    }
    class Settlement {
        +payer str
        +payee str
        +amount int
    }
    Split <|.. EqualSplit
    Split <|.. ExactSplit
    Split <|.. PercentSplit
    Splitwise ..> Split : uses
    Splitwise o-- Expense
    Splitwise ..> Settlement : returns
```

## Main flow

```mermaid
sequenceDiagram
    participant U as Caller
    participant A as Splitwise
    participant S as Split
    U->>A: add_expense(paid_by, amount, split)
    A->>A: validate amount and payer
    A->>S: shares(amount)
    alt shares do not add up
        S-->>A: InvalidSplitError
        A-->>U: InvalidSplitError, ledger untouched
    else valid
        S-->>A: share per user
        A->>A: validate users and group membership
        A->>A: credit payer, debit each share
        A-->>U: Expense
    end
    U->>A: simplify_debts()
    loop while a debtor and a creditor remain
        A->>A: pop largest debtor and largest creditor
        A->>A: settle min of the two, push back the remainder
    end
    A-->>U: list of Settlement
```

## Rounding rules

Shares must always sum to the expense amount exactly, so leftovers are assigned deterministically:

- Equal split: `divmod(amount, n)`; the first `remainder` participants (in the order given) pay one extra minor unit. Splitting 100 three ways gives 34, 33, 33.
- Percentage split: each exact share is computed as a `Fraction`, floored, and the leftover units go to the participants with the largest truncated remainder (largest-remainder method).

## Key design decisions and trade-offs

| Decision | Pattern | Why | Trade-off |
| --- | --- | --- | --- |
| Split rule behind `Split.shares(amount)` | Strategy | A new split type (by shares, by item) is a new class; `add_expense` never grows an `if` ladder. | The caller constructs a split object instead of passing a flag. |
| Integer minor units, `Fraction` for percentages | - | `0.1 + 0.2 != 0.3` in binary floats; with integers the invariant "balances sum to zero" holds exactly. Floats are rejected at the boundary. | Display formatting is the caller's job. |
| Store one net balance per user, not a pairwise "who owes whom" matrix | - | O(1) update per participant and exactly the input `simplify_debts` needs. | The original pairwise history is recoverable only from the expense list. |
| Validate everything before mutating | Fail-fast | A rejected expense leaves no partial state; no rollback code needed. | Shares are computed even for expenses that are later rejected for an unknown user. |
| Greedy largest-debtor / largest-creditor matching | Greedy with two heaps | Each payment clears at least one person, so at most `n - 1` payments, in O(n log n). | Not always the true minimum. The exact minimum requires finding the maximum number of zero-sum subsets, which is NP-hard; greedy is the standard interview answer and is "minimal-ish". |
| `simplify_debts` is a pure query | Command-query separation | Suggesting payments must not pretend they happened; `settle` records real ones. | Two calls to settle up. |
| Group ledger kept beside the overall ledger | - | Per-group and overall balances are both O(1) to read. | Each group expense updates two maps. |

## Complexity

`p` is the number of participants in an expense, `n` the number of users with a non-zero balance.

| Operation | Time | Space |
| --- | --- | --- |
| `add_expense` (equal, exact) | O(p) | O(p) for the stored shares |
| `add_expense` (percentage) | O(p log p) for the remainder sort | O(p) |
| `settle`, `balance_of` | O(1) | O(1) |
| `balances` | O(users) copy | O(users) |
| `simplify_debts` | O(n log n) | O(n) |

## Concurrency considerations

- The class is single-threaded by design, which is what a machine-coding round expects. `add_expense` is a read-validate-write sequence, so sharing one instance across threads needs one lock around every public method (a coarse lock is enough: operations are short and CPU-only).
- In a real service the ledger lives in a database. Each expense is one transaction that inserts the expense row and updates balance rows; ordering the row updates by user id avoids deadlocks. An idempotency key per request prevents a retried call from recording the same expense twice.
- `simplify_debts` works on a copy of the balances, so it can run on a snapshot without blocking writers.

## How an interviewer extends this

| Follow-up | How the design accommodates it |
| --- | --- |
| Split by shares (2:1:1) or by item | Add a `Split` subclass; nothing else changes. |
| Multiple payers | Replace `paid_by` with a map of payer to amount; the ledger update loop credits each payer instead of one. |
| Multiple currencies | Key the balance maps by `(user, currency)`; simplification runs per currency. |
| "Show me who I owe" pairwise view | Maintain a second map keyed by `(debtor, creditor)` updated in the same loop, or derive it from the expense list. |
| Delete or edit an expense | Shares are stored on the `Expense`, so applying the inverse of those shares undoes it exactly. |
| Exact minimum number of transactions | Swap the body of `simplify_debts` for a subset-sum search with bitmask DP for small groups; the method signature stays the same. |

## Run the tests

From the repository root:

```bash
.venv/bin/pytest content/system-design/lld-machine-coding/splitwise -q
```
