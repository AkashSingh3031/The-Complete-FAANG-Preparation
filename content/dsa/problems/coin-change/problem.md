# Coin Change

**Level:** intermediate · **Topics:** dynamic-programming · **Sheets:** blind-75, neetcode-150, babbar-450 · [Original problem](https://leetcode.com/problems/coin-change/)

## Problem

Given coin denominations (unlimited supply of each) and an amount, return the fewest coins that make up the amount, or `-1` if it cannot be made.

### Input / output format (used by `tests.json`)

Line 1: the coin denominations. Line 2: `amount`. Output: the fewest coins needed, or `-1`.

Example input:

```text
1 2 5
11
```

Example output:

```text
3
```

## Layer 1 - Intuition (beginner)

Greedy 'largest coin first' is wrong in general: with coins `[1, 3, 4]` and amount `6` greedy gives `4+1+1` (3 coins) but `3+3` uses 2. Trying every combination recursively is exponential.

## Layer 2 - Optimal approach (intermediate)

Let `dp[a]` be the fewest coins for amount `a`, with `dp[0] = 0`. For every amount from 1 upward, try each coin `c <= a`: `dp[a] = min(dp[a], dp[a - c] + 1)`. Use a sentinel larger than any real answer (`amount + 1`) for 'impossible'.

**Complexity:** time `O(amount * coins)`, space `O(amount)`.

## Layer 3 - Going deeper (experienced)

- This is the unbounded knapsack / shortest path in a graph where amounts are nodes; BFS from 0 finds the same answer.
- Counting the number of ways (Coin Change II) needs the coin loop on the outside to avoid counting permutations.
- Greedy is optimal only for 'canonical' coin systems such as most real currencies.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
