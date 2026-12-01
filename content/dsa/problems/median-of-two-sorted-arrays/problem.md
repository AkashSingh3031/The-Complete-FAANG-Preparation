# Median of Two Sorted Arrays

**Level:** experienced · **Topics:** array, binary-search, divide-and-conquer · **Sheets:** neetcode-150, striver-sde, babbar-450 · [Original problem](https://leetcode.com/problems/median-of-two-sorted-arrays/)

## Problem

Given two sorted arrays, return the median of all their elements combined. The required running time is `O(log(m + n))`.

### Input / output format (used by `tests.json`)

Line 1: first sorted array. Line 2: second sorted array (one of them may be empty, not both). Output: the median with one decimal place.

Example input:

```text
1 3
2
```

Example output:

```text
2.0
```

## Layer 1 - Intuition (beginner)

Merge the two arrays (or just walk the merge until the middle): `O(m + n)`.

## Layer 2 - Optimal approach (intermediate)

Split the combined data into a left half and a right half of equal size (the left gets the extra element when the total is odd). If the left half takes `i` elements from the shorter array `A`, it must take `j = half - i` from `B`. The split is correct when `A[i-1] <= B[j]` and `B[j-1] <= A[i]`. Binary-search `i` on the shorter array: if `A[i-1] > B[j]` take fewer from `A`, otherwise take more. Use minus/plus infinity for missing neighbours at the edges. The median is then the max of the left side (odd total) or the average of that and the min of the right side (even total).

**Complexity:** time `O(log(min(m, n)))`, space `O(1)`.

## Layer 3 - Going deeper (experienced)

- Searching the shorter array guarantees `j` stays in range and gives `O(log(min(m, n)))`.
- The same partition idea finds the k-th smallest element of two sorted arrays.
- Average with `(a + b) / 2.0` in floating point (or 64-bit) to avoid 32-bit overflow.
- For `k` sorted arrays or streams, use heaps or a binary search on the value range instead.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
