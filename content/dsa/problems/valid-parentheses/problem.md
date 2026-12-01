# Valid Parentheses

**Level:** beginner · **Topics:** string, stack · **Sheets:** blind-75, neetcode-150, striver-sde, babbar-450 · [Original problem](https://leetcode.com/problems/valid-parentheses/)

## Problem

A string of brackets is valid if every opening bracket is closed by the same type of bracket in the correct order. Decide whether the input is valid.

### Input / output format (used by `tests.json`)

Line 1: a string of the characters `()[]{}` (may be empty). Output: `true` or `false`.

Example input:

```text
()
```

Example output:

```text
true
```

## Layer 1 - Intuition (beginner)

Repeatedly delete adjacent pairs `()`, `[]`, `{}` until nothing changes; the string is valid if it becomes empty. That is `O(n^2)`.

## Layer 2 - Optimal approach (intermediate)

The most recently opened bracket must be the first one closed: a stack. Push every opening bracket; on a closing bracket the stack must be non-empty and its top must be the matching opener. At the end the stack must be empty.

**Complexity:** time `O(n)`, space `O(n)`.

## Layer 3 - Going deeper (experienced)

- With a single bracket type a counter is enough; the stack is needed only because types can interleave.
- Related: minimum removals to make valid, longest valid parentheses (DP or stack of indices), generating all valid strings (backtracking).

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
