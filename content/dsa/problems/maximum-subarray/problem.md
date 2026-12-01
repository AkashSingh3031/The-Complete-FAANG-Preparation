# Maximum Subarray (Kadane's Algorithm)

**Level:** beginner · **Topics:** array, dynamic-programming · **Sheets:** blind-75, neetcode-150, striver-sde, babbar-450 · [Original problem](https://leetcode.com/problems/maximum-subarray/)

## Problem

Find the contiguous non-empty subarray with the largest sum and return that sum.

### Input / output format (used by `tests.json`)

Line 1: `nums` (at least one number). Output: the largest sum of a non-empty contiguous subarray.

Example input:

```text
-2 1 -3 4 -1 2 1 -5 4
```

Example output:

```text
6
```

## Layer 1 - Intuition (beginner)

Compute the sum of every subarray `nums[i..j]` with two loops (extend `j` and keep a running sum): `O(n^2)`.

## Layer 2 - Optimal approach (intermediate)

Let `cur` be the best sum of a subarray that ends exactly at the current element. Either extend the previous subarray or start fresh: `cur = max(x, cur + x)`. The answer is the largest `cur` seen. Initialise with the first element, not `0`, so that an all-negative array returns its largest element.

**Complexity:** time `O(n)`, space `O(1)`.

## Layer 3 - Going deeper (experienced)

- To return the subarray itself, remember where the current run started and update the best `(start, end)` when the best sum improves.
- Divide and conquer gives `O(n log n)` and generalises to a segment tree that answers range maximum-subarray queries with updates.
- Sums can exceed 32 bits; the reference solutions accumulate in 64 bits.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
