# Top K Frequent Elements

**Level:** intermediate · **Topics:** array, hash-map, bucket-sort, heap · **Sheets:** blind-75, neetcode-150 · [Original problem](https://leetcode.com/problems/top-k-frequent-elements/)

## Problem

Return the `k` most frequent elements of `nums`. The answer is guaranteed to be unique.

### Input / output format (used by `tests.json`)

Line 1: `nums`. Line 2: `k`. Output: the `k` most frequent values in ascending order (the tests have a unique answer).

Example input:

```text
1 1 1 2 2 3
2
```

Example output:

```text
1 2
```

## Layer 1 - Intuition (beginner)

Count each value with a hash map, sort the distinct values by count and take the first `k`: `O(n log n)`.

## Layer 2 - Optimal approach (intermediate)

A count can only be between 1 and `n`, so bucket the values by count: `bucket[c]` holds every value that appears `c` times. Walk the buckets from `n` down to 1 and collect values until `k` are found. No comparison sort is needed, so the whole thing is `O(n)`.

**Complexity:** time `O(n)`, space `O(n)`.

## Layer 3 - Going deeper (experienced)

- A min-heap of size `k` gives `O(n log k)` and works on a stream.
- Quickselect on the counts is `O(n)` average with `O(1)` extra space beyond the map.
- For unbounded streams with limited memory, Count-Min Sketch plus a heap gives approximate heavy hitters.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
