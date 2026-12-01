# Merge Two Sorted Lists

**Level:** beginner · **Topics:** linked-list, two-pointers · **Sheets:** blind-75, neetcode-150, striver-sde · [Original problem](https://leetcode.com/problems/merge-two-sorted-lists/)

## Problem

Merge two sorted linked lists into one sorted list by splicing together their nodes.

### Input / output format (used by `tests.json`)

Line 1: first sorted list. Line 2: second sorted list (either may be empty). Output: the merged sorted list.

Example input:

```text
1 2 4
1 3 4
```

Example output:

```text
1 1 2 3 4 4
```

## Layer 1 - Intuition (beginner)

Collect all values, sort them and build a new list: `O((n+m) log(n+m))` and it ignores that the inputs are already sorted.

## Layer 2 - Optimal approach (intermediate)

Use a dummy head so the first node needs no special case. Repeatedly attach the smaller of the two front nodes to the tail and advance that list. When one list runs out, attach the rest of the other. Taking from the first list on ties keeps the merge stable.

**Complexity:** time `O(n + m)`, space `O(1)`.

## Layer 3 - Going deeper (experienced)

- This is the merge step of merge sort; on linked lists it needs no extra memory, which is why merge sort is the standard sort for lists.
- Merging `k` lists: use a min-heap of the `k` fronts (`O(N log k)`) or merge pairwise.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
