# Longest Substring Without Repeating Characters

**Level:** intermediate · **Topics:** string, sliding-window, hash-map · **Sheets:** blind-75, neetcode-150, striver-sde · [Original problem](https://leetcode.com/problems/longest-substring-without-repeating-characters/)

## Problem

Return the length of the longest substring of `s` in which no character repeats.

### Input / output format (used by `tests.json`)

Line 1: `s` (may be empty; may contain spaces). Output: the length.

Example input:

```text
abcabcbb
```

Example output:

```text
3
```

## Layer 1 - Intuition (beginner)

Check every substring for duplicates: `O(n^3)`, or `O(n^2)` by extending from each start until a repeat.

## Layer 2 - Optimal approach (intermediate)

Slide a window `[left, right]` that never contains a repeat. Store the last index of each character. When `s[right]` was last seen at an index inside the window, jump `left` to one past that index. The `max` in `left = max(left, last + 1)` matters: an old occurrence that is already outside the window must not move `left` backwards.

**Complexity:** time `O(n)`, space `O(min(n, alphabet))`.

## Layer 3 - Going deeper (experienced)

- The 'shrink until valid' window with a set is also `O(n)` (each character enters and leaves once) and generalises to 'at most k distinct characters'.
- For ASCII input a fixed 128/256-entry array is faster than a hash map.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
