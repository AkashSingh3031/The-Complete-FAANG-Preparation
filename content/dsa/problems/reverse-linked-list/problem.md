# Reverse Linked List

**Level:** beginner · **Topics:** linked-list · **Sheets:** blind-75, neetcode-150, striver-sde, babbar-450 · [Original problem](https://leetcode.com/problems/reverse-linked-list/)

## Problem

Reverse a singly linked list and return the new head.

### Input / output format (used by `tests.json`)

Line 1: the list values from head to tail (may be empty). Output: the reversed list.

Example input:

```text
1 2 3 4 5
```

Example output:

```text
5 4 3 2 1
```

## Layer 1 - Intuition (beginner)

Copy the values into an array, then write them back in reverse order. It works but uses `O(n)` extra memory and does not change the links.

## Layer 2 - Optimal approach (intermediate)

Walk the list once with three pointers. For each node, remember its `next`, point the node back at `prev`, then advance: `prev` becomes the current node and the current node becomes the saved `next`. When the walk ends, `prev` is the new head.

**Complexity:** time `O(n)`, space `O(1)`.

## Layer 3 - Going deeper (experienced)

- The recursive version is elegant but uses `O(n)` stack and can overflow on long lists.
- The same pointer dance is the building block for reversing a sub-list, reversing in groups of `k`, and checking a palindrome list in `O(1)` space.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
