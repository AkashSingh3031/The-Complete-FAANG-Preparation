# Longest Increasing Subsequence

**Level:** intermediate · **Topics:** dynamic-programming, binary-search · **Sheets:** blind-75, neetcode-150, striver-sde, babbar-450 · [Original problem](https://leetcode.com/problems/longest-increasing-subsequence/)

## Problem

Return the length of the longest strictly increasing subsequence of `nums` (elements need not be adjacent).

### Input / output format (used by `tests.json`)

Line 1: `nums` (may be empty). Output: the length of the longest strictly increasing subsequence.

Example input:

```text
10 9 2 5 3 7 101 18
```

Example output:

```text
4
```

## Layer 1 - Intuition (beginner)

`dp[i]` = length of the longest increasing subsequence ending at `i` = 1 + the best `dp[j]` over earlier `j` with `nums[j] < nums[i]`. That is `O(n^2)`.

## Layer 2 - Optimal approach (intermediate)

Maintain `tails`, where `tails[k]` is the smallest possible last value of an increasing subsequence of length `k+1`. `tails` is always sorted. For each number, binary-search the first entry `>= x`: replace it with `x` (a better, smaller tail), or append `x` if every entry is smaller. The answer is the length of `tails`. Note that `tails` is generally **not** an actual subsequence, only its length is meaningful.

**Complexity:** time `O(n log n)`, space `O(n)`.

## Layer 3 - Going deeper (experienced)

- Use 'first entry `> x`' (upper bound) instead to get the longest non-decreasing subsequence.
- To reconstruct a subsequence, store for each element the index of its predecessor.
- Related: Russian Doll Envelopes (sort then LIS), patience sorting, and Dilworth's theorem (minimum number of decreasing sequences covering the array).

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
