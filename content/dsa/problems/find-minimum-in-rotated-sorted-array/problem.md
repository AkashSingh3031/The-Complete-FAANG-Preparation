# Find Minimum in Rotated Sorted Array

**Level:** intermediate · **Topics:** array, binary-search · **Sheets:** blind-75, neetcode-150 · [Original problem](https://leetcode.com/problems/find-minimum-in-rotated-sorted-array/)

## Problem

Find the minimum element of a rotated sorted array of distinct integers in `O(log n)`.

### Input / output format (used by `tests.json`)

Line 1: `nums` (sorted, distinct, rotated between 0 and n-1 times). Output: the minimum element.

Example input:

```text
3 4 5 1 2
```

Example output:

```text
1
```

## Layer 1 - Intuition (beginner)

Scan for the smallest element: `O(n)`.

## Layer 2 - Optimal approach (intermediate)

Compare the middle element with the **rightmost** element of the range. If `nums[mid] > nums[hi]`, the minimum is strictly to the right of `mid` (`lo = mid + 1`). Otherwise `mid` could itself be the minimum, so keep it (`hi = mid`). The loop stops when `lo == hi`, which is the answer.

**Complexity:** time `O(log n)`, space `O(1)`.

## Layer 3 - Going deeper (experienced)

- Comparing with `nums[lo]` instead does not work on an array that is not rotated at all; comparing with `nums[hi]` handles that case naturally.
- With duplicates, when `nums[mid] == nums[hi]` do `hi--`; worst case `O(n)`.
- The index found is the rotation count, which lets you map any index back to the sorted order.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
