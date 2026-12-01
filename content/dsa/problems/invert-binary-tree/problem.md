# Invert Binary Tree

**Level:** beginner · **Topics:** tree, dfs · **Sheets:** blind-75, neetcode-150, babbar-450 · [Original problem](https://leetcode.com/problems/invert-binary-tree/)

## Problem

Invert a binary tree: swap the left and right child of every node. (The tests print the pre-order traversal of the result.)

### Input / output format (used by `tests.json`)

Line 1: the tree in level order with `null` for missing children. Output: the **pre-order traversal** of the inverted tree (empty line for an empty tree).

Example input:

```text
4 2 7 1 3 6 9
```

Example output:

```text
4 7 9 6 2 3 1
```

## Layer 1 - Intuition (beginner)

Inverting a tree means mirroring it. Mirror the root by swapping its two children; the subtrees then need the same treatment.

## Layer 2 - Optimal approach (intermediate)

Recursively: swap the children of the current node, then invert each child. The order (swap before or after recursing) does not matter as long as every node is swapped exactly once.

**Complexity:** time `O(n)`, space `O(h)`.

## Layer 3 - Going deeper (experienced)

- An explicit stack or queue avoids recursion-depth limits on skewed trees.
- Two trees are mirror images exactly when one equals the inversion of the other; that observation solves Symmetric Tree.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
