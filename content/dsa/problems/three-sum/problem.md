# 3Sum

**Level:** intermediate · **Topics:** array, two-pointers, sorting · **Sheets:** blind-75, neetcode-150, striver-sde, babbar-450 · [Original problem](https://leetcode.com/problems/3sum/)

## Problem

Return all unique triplets `[a, b, c]` from `nums` with `a + b + c = 0`. The result must not contain duplicate triplets.

### Input / output format (used by `tests.json`)

Line 1: `nums`. Output: one triplet per line, each in ascending order, triplets in lexicographic order. No output lines if there is none.

Example input:

```text
-1 0 1 2 -1 -4
```

Example output:

```text
-1 -1 2
-1 0 1
```

## Layer 1 - Intuition (beginner)

Three nested loops over all triples, with a set to remove duplicates: `O(n^3)`.

## Layer 2 - Optimal approach (intermediate)

Sort the array. Fix the smallest element `nums[i]`, then find pairs in the remainder that sum to `-nums[i]` with two pointers moving inward. Skip equal neighbours for `i` and, after recording a triplet, for both pointers; that removes duplicates without a set. Stop early once `nums[i] > 0`.

**Complexity:** time `O(n^2)`, space `O(1) extra`.

## Layer 3 - Going deeper (experienced)

- Fixing one element reduces k-Sum to (k-1)-Sum; the base case is the two-pointer 2-Sum, giving `O(n^(k-1))`.
- 3Sum is believed to need about `n^2` time in general; many geometry problems are '3SUM-hard'.
- Use 64-bit sums if values can approach the 32-bit limit.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
