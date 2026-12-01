# Best Time to Buy and Sell Stock

**Level:** beginner · **Topics:** array, greedy · **Sheets:** blind-75, neetcode-150, striver-sde, babbar-450 · [Original problem](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/)

## Problem

`prices[i]` is the price of a stock on day `i`. Buy on one day and sell on a later day. Return the maximum profit, or `0` if no profit is possible.

### Input / output format (used by `tests.json`)

Line 1: `prices` (space-separated). Output: the maximum profit.

Example input:

```text
7 1 5 3 6 4
```

Example output:

```text
5
```

## Layer 1 - Intuition (beginner)

For every buy day, try every later sell day and keep the best difference: `O(n^2)`.

## Layer 2 - Optimal approach (intermediate)

The best sale on day `i` uses the cheapest price seen on days `0..i-1`. Scan once, tracking the minimum price so far and the best `price - min_so_far`.

**Complexity:** time `O(n)`, space `O(1)`.

## Layer 3 - Going deeper (experienced)

- This is the 'maximum difference with order constraint' pattern; it is also Kadane's algorithm on the array of daily differences.
- Variants: unlimited transactions (sum every positive difference), at most `k` transactions (DP over `k`), cooldown or fee (state machine DP).
- For a stream of prices, the two running values are all the state you need.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
