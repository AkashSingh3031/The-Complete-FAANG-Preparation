# Contains Duplicate

**Level:** beginner · **Topics:** array, hash-set · **Sheets:** blind-75, neetcode-150 · [Original problem](https://leetcode.com/problems/contains-duplicate/)

## Problem

Return `true` if any value appears at least twice in `nums`, and `false` if every element is distinct.

### Input / output format (used by `tests.json`)

Line 1: `nums` (may be empty). Output: `true` or `false`.

Example input:

```text
1 2 3 1
```

Example output:

```text
true
```

## Layer 1 - Intuition (beginner)

Compare every pair (`O(n^2)`), or sort and compare neighbours (`O(n log n)`, no extra memory if sorting in place).

## Layer 2 - Optimal approach (intermediate)

Insert the values into a hash set one by one; the first value that is already present is a duplicate.

**Complexity:** time `O(n)`, space `O(n)`.

## Layer 3 - Going deeper (experienced)

- Sorting vs hashing is a time/space trade-off; hashing also has worse constant factors and cache behaviour.
- If values are bounded (for example `0..n`), a bitmap or in-place index marking gives `O(1)` extra space.
- For data too large for memory, a Bloom filter answers 'probably seen' and an external sort gives the exact answer.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
