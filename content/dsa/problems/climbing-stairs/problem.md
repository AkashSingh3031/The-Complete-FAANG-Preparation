# Climbing Stairs

**Level:** beginner · **Topics:** dynamic-programming, math · **Sheets:** blind-75, neetcode-150 · [Original problem](https://leetcode.com/problems/climbing-stairs/)

## Problem

You climb a staircase of `n` steps taking 1 or 2 steps at a time. In how many distinct ways can you reach the top?

### Input / output format (used by `tests.json`)

Line 1: `n` (0 <= n <= 90). Output: the number of ways.

Example input:

```text
2
```

Example output:

```text
2
```

## Layer 1 - Intuition (beginner)

The last move was either a 1-step from stair `n-1` or a 2-step from stair `n-2`, so `ways(n) = ways(n-1) + ways(n-2)`. Plain recursion recomputes the same values over and over: `O(2^n)`.

## Layer 2 - Optimal approach (intermediate)

Compute the values bottom-up. Only the previous two values are ever needed, so two variables replace the whole table. `ways(0) = 1` (one way to stay put) and `ways(1) = 1`.

**Complexity:** time `O(n)`, space `O(1)`.

## Layer 3 - Going deeper (experienced)

- These are the Fibonacci numbers; matrix exponentiation or fast doubling gives `O(log n)`.
- The result overflows 32 bits at `n = 46` and 64 bits at `n = 92`, which is why real problems ask for the answer modulo a prime.
- Generalisation: steps from a set `S` gives `ways(n) = sum(ways(n - s))`, the unbounded 'count compositions' DP.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
