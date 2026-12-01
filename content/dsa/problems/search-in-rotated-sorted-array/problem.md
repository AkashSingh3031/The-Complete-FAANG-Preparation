# Search in Rotated Sorted Array

**Level:** intermediate · **Topics:** array, binary-search · **Sheets:** blind-75, neetcode-150, striver-sde, babbar-450 · [Original problem](https://leetcode.com/problems/search-in-rotated-sorted-array/)

## Problem

A sorted array of distinct integers has been rotated (for example `[0,1,2,4,5,6,7]` -> `[4,5,6,7,0,1,2]`). Find the index of `target` in `O(log n)`, or return `-1`.

### Input / output format (used by `tests.json`)

Line 1: `nums` (a sorted array of distinct values rotated at an unknown pivot). Line 2: `target`. Output: its index or `-1`.

Example input:

```text
4 5 6 7 0 1 2
0
```

Example output:

```text
4
```

## Layer 1 - Intuition (beginner)

Linear scan is `O(n)`. Alternatively find the pivot first and run two ordinary binary searches.

## Layer 2 - Optimal approach (intermediate)

Cut the range at `mid`: at least one of the two halves is always sorted. If `nums[lo] <= nums[mid]` the left half is sorted, so check whether the target lies inside `[nums[lo], nums[mid])`; if it does search left, otherwise search right. Mirror the logic when the right half is the sorted one.

**Complexity:** time `O(log n)`, space `O(1)`.

## Layer 3 - Going deeper (experienced)

- With duplicates (`nums[lo] == nums[mid] == nums[hi]`) you cannot tell which half is sorted; shrinking both ends by one handles it but the worst case becomes `O(n)`.
- The `<=` in `nums[lo] <= nums[mid]` matters for two-element ranges where `lo == mid`.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
