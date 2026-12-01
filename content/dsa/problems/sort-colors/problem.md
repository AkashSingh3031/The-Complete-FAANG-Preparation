# Sort Colors (Dutch National Flag)

**Level:** beginner · **Topics:** array, two-pointers · **Sheets:** neetcode-150, striver-sde, babbar-450 · [Original problem](https://leetcode.com/problems/sort-colors/)

## Problem

Sort an array of 0s, 1s and 2s in place, in one pass, without using a library sort.

### Input / output format (used by `tests.json`)

Line 1: an array containing only `0`, `1` and `2`. Output: the sorted array.

Example input:

```text
2 0 2 1 1 0
```

Example output:

```text
0 0 1 1 2 2
```

## Layer 1 - Intuition (beginner)

Count how many 0s, 1s and 2s there are, then overwrite the array (two passes).

## Layer 2 - Optimal approach (intermediate)

Maintain three regions with pointers `low`, `mid`, `high`: everything before `low` is 0, between `low` and `mid` is 1, after `high` is 2, and `mid..high` is unknown. Look at `nums[mid]`: a 0 is swapped to `low` (advance both), a 1 stays (advance `mid`), a 2 is swapped to `high` (shrink `high` but do **not** advance `mid`, because the swapped-in value is still unknown).

**Complexity:** time `O(n)`, space `O(1)`.

## Layer 3 - Going deeper (experienced)

- This is the 3-way partition used by quicksort to handle many equal keys efficiently.
- It generalises to partitioning around any pivot value, and to `k` colours with counting sort.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
