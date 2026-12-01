# Maximum Depth of Binary Tree

**Level:** beginner · **Topics:** tree, dfs, bfs · **Sheets:** blind-75, neetcode-150, striver-sde, babbar-450 · [Original problem](https://leetcode.com/problems/maximum-depth-of-binary-tree/)

## Problem

Return the maximum depth of a binary tree: the number of nodes on the longest path from the root down to a leaf.

### Input / output format (used by `tests.json`)

Line 1: the tree in level order with `null` for missing children (LeetCode format; empty line = empty tree). Output: the depth.

Example input:

```text
3 9 20 null null 15 7
```

Example output:

```text
3
```

## Layer 1 - Intuition (beginner)

The depth of a tree is 1 (the root) plus the depth of its deeper subtree. An empty tree has depth 0.

## Layer 2 - Optimal approach (intermediate)

Translate the definition directly into recursion: `depth(node) = 0` if the node is null, otherwise `1 + max(depth(left), depth(right))`. Every node is visited once.

**Complexity:** time `O(n)`, space `O(h)`.

## Layer 3 - Going deeper (experienced)

- Recursion depth equals the tree height `h`; on a degenerate (linked-list shaped) tree that is `n` and can overflow the call stack. An iterative BFS counting levels uses `O(width)` memory instead.
- The same post-order shape (combine the children's answers) solves diameter, balanced-tree check and maximum path sum.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
