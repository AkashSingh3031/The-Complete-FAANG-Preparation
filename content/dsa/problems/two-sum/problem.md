# Two Sum

**Level:** beginner · **Topics:** array, hash-map · **Sheets:** blind-75, neetcode-150, striver-sde · [Original problem](https://leetcode.com/problems/two-sum/)

## Problem

Given an array of integers `nums` and an integer `target`, return the indices of the two numbers that add up to `target`. Exactly one valid pair exists and the same element may not be used twice.

### Input / output format (used by `tests.json`)

Line 1: the array `nums` (space-separated). Line 2: `target`. Output: the two indices (0-based), smaller first.

Example input:

```text
2 7 11 15
9
```

Example output:

```text
0 1
```

## Layer 1 - Intuition (beginner)

Try every pair `(i, j)` with two nested loops and return the first pair whose sum is `target`. This is `O(n^2)`: fine for a few hundred numbers, too slow for 10^5.

## Layer 2 - Optimal approach (intermediate)

While scanning left to right, the partner of `nums[i]` must be `target - nums[i]`. Keep a hash map from value to index of everything seen so far; for each element, look its partner up before inserting the element itself. Looking up *before* inserting is what prevents using the same element twice.

**Complexity:** time `O(n)`, space `O(n)`.

## Layer 3 - Going deeper (experienced)

- If the array is already sorted, two pointers give `O(1)` extra space.
- If the same array is queried with many targets, build the map once.
- When the values are huge or streamed, the map is the memory bottleneck; sorting an index array and using two pointers trades time for space.
- `nums[i] + nums[j]` can overflow 32-bit integers in C++/Java for large inputs; compute `target - nums[i]` in 64 bits if the constraints allow it.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
