# Trapping Rain Water

**Level:** experienced · **Topics:** array, two-pointers, stack · **Sheets:** neetcode-150, striver-sde, babbar-450 · [Original problem](https://leetcode.com/problems/trapping-rain-water/)

## Problem

Given an elevation map where each bar has width 1, compute how much water it traps after raining.

### Input / output format (used by `tests.json`)

Line 1: `height` (may be empty). Output: total units of trapped water.

Example input:

```text
0 1 0 2 1 0 1 3 2 1 2 1
```

Example output:

```text
6
```

## Layer 1 - Intuition (beginner)

Water above bar `i` is `min(tallest bar to its left, tallest bar to its right) - height[i]` (never negative). Recomputing both maxima for every bar is `O(n^2)`; precomputing prefix and suffix maxima makes it `O(n)` time with `O(n)` space.

## Layer 2 - Optimal approach (intermediate)

Use two pointers and two running maxima. If `height[lo] < height[hi]`, then the right side is guaranteed to have a wall at least as tall as `height[lo]`, so the water above `lo` depends only on `left_max`: add `left_max - height[lo]` and advance `lo`. Otherwise do the symmetric step for `hi`. This removes the two extra arrays.

**Complexity:** time `O(n)`, space `O(1)`.

## Layer 3 - Going deeper (experienced)

- A monotonic stack computes the same total layer by layer (horizontal slabs) and extends to related problems like Largest Rectangle in Histogram.
- The 2-D version (Trapping Rain Water II) needs a min-heap flood fill from the border.
- Totals can exceed 32 bits for large inputs; the solutions accumulate in 64 bits.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
