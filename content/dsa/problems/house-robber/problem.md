# House Robber

**Level:** intermediate · **Topics:** dynamic-programming, array · **Sheets:** blind-75, neetcode-150 · [Original problem](https://leetcode.com/problems/house-robber/)

## Problem

Houses in a row each hold some money. You cannot rob two adjacent houses. Return the maximum amount you can rob.

### Input / output format (used by `tests.json`)

Line 1: `nums`, the money in each house (may be empty). Output: the maximum amount.

Example input:

```text
1 2 3 1
```

Example output:

```text
4
```

## Layer 1 - Intuition (beginner)

For each house decide rob / skip and try all combinations (`O(2^n)`). Greedy 'take every other house' fails: for `[2, 1, 1, 2]` the best is houses 0 and 3 (total 4).

## Layer 2 - Optimal approach (intermediate)

Let `best(i)` be the answer for the first `i` houses. For house `i` either skip it (`best(i-1)`) or rob it and add the best of the houses before its neighbour (`best(i-2) + nums[i]`). Keep only the last two values.

**Complexity:** time `O(n)`, space `O(1)`.

## Layer 3 - Going deeper (experienced)

- Circular street (House Robber II): solve the line twice, once without the first house and once without the last.
- On a tree (House Robber III): return a pair (rob this node, skip this node) from each subtree.
- General form: maximum-weight independent set, easy on paths and trees, NP-hard on general graphs.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
