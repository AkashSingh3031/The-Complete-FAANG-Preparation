# Binary Search

**Level:** beginner · **Topics:** array, binary-search · **Sheets:** neetcode-150 · [Original problem](https://leetcode.com/problems/binary-search/)

## Problem

Given a sorted array of distinct integers and a target, return the index of the target or `-1` if it is absent. The algorithm must run in `O(log n)`.

### Input / output format (used by `tests.json`)

Line 1: `nums`, sorted ascending with distinct values (may be empty). Line 2: `target`. Output: its index, or `-1`.

Example input:

```text
-1 0 3 5 9 12
9
```

Example output:

```text
4
```

## Layer 1 - Intuition (beginner)

Scan every element (`O(n)`). That ignores the fact that the array is sorted.

## Layer 2 - Optimal approach (intermediate)

Keep an inclusive range `[lo, hi]` that must contain the target if it exists. Compare the middle element: equal means found; smaller means the target is to the right (`lo = mid + 1`); larger means it is to the left (`hi = mid - 1`). Two details: the loop runs while `lo <= hi` (a one-element range still needs checking), and the middle is `lo + (hi - lo) / 2` to avoid integer overflow.

**Complexity:** time `O(log n)`, space `O(1)`.

## Layer 3 - Going deeper (experienced)

- The same loop with a different invariant finds the first position `>= target` (lower bound), which is what most real uses need (insert position, counting occurrences, range queries).
- Binary search works on any monotonic predicate, not just arrays: 'binary search on the answer' (Koko eating bananas, ship capacity, aggressive cows).
- On disk or over the network, B-trees and interpolation/exponential search reduce the number of expensive probes.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
