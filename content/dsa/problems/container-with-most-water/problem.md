# Container With Most Water

**Level:** intermediate · **Topics:** array, two-pointers, greedy · **Sheets:** blind-75, neetcode-150 · [Original problem](https://leetcode.com/problems/container-with-most-water/)

## Problem

`height[i]` is the height of a vertical line at position `i`. Choose two lines that, together with the x-axis, hold the most water and return that area (`width x min(height)`).

### Input / output format (used by `tests.json`)

Line 1: `height`. Output: the maximum area.

Example input:

```text
1 8 6 2 5 4 8 3 7
```

Example output:

```text
49
```

## Layer 1 - Intuition (beginner)

Try every pair of lines: `O(n^2)`.

## Layer 2 - Optimal approach (intermediate)

Start with the widest container (first and last line). The area is limited by the shorter line; moving the taller line inward can only reduce the width without raising the limit, so it can never help. Therefore always move the pointer at the **shorter** line inward, tracking the best area.

**Complexity:** time `O(n)`, space `O(1)`.

## Layer 3 - Going deeper (experienced)

- Proof sketch: when the shorter line is at `i`, every container `(i, k)` with `k < j` has width smaller and height at most `height[i]`, so `(i, j)` is the best container that uses `i` and `i` can be discarded.
- Do not confuse with Trapping Rain Water, where every bar holds water above it.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
