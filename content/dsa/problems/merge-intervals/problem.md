# Merge Intervals

**Level:** intermediate · **Topics:** array, sorting, intervals · **Sheets:** blind-75, neetcode-150, striver-sde, babbar-450 · [Original problem](https://leetcode.com/problems/merge-intervals/)

## Problem

Merge all overlapping intervals and return the non-overlapping intervals that cover the same ranges. Intervals that only touch (`[1,4]` and `[4,5]`) count as overlapping.

### Input / output format (used by `tests.json`)

Line 1: `n`. Next `n` lines: `start end`. Output: the merged intervals, one per line, sorted by start.

Example input:

```text
4
1 3
2 6
8 10
15 18
```

Example output:

```text
1 6
8 10
15 18
```

## Layer 1 - Intuition (beginner)

Repeatedly look for any two intervals that overlap and replace them by their union until nothing changes: `O(n^2)` or worse.

## Layer 2 - Optimal approach (intermediate)

Sort by start. Walk through the intervals keeping the last merged interval: if the next one starts at or before the current end, extend the end to `max(end, next.end)`; otherwise start a new merged interval. Taking the `max` handles an interval that is completely contained in the previous one.

**Complexity:** time `O(n log n)`, space `O(n)`.

## Layer 3 - Going deeper (experienced)

- If intervals arrive online, keep them in an ordered map (interval tree / `std::map`) and merge on insert in `O(log n)` amortised.
- A sweep line over +1/-1 events answers related questions: maximum overlap, meeting rooms needed.
- With small integer endpoints, a difference array avoids sorting.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
