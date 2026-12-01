# Valid Anagram

**Level:** beginner · **Topics:** string, hash-map · **Sheets:** blind-75, neetcode-150 · [Original problem](https://leetcode.com/problems/valid-anagram/)

## Problem

Return `true` if `t` is an anagram of `s` (same letters with the same counts, in any order).

### Input / output format (used by `tests.json`)

Line 1: `s`. Line 2: `t`. Lowercase English letters. Output: `true` or `false`.

Example input:

```text
anagram
nagaram
```

Example output:

```text
true
```

## Layer 1 - Intuition (beginner)

Sort both strings and compare them: `O(n log n)`.

## Layer 2 - Optimal approach (intermediate)

If the lengths differ the answer is `false`. Otherwise count letters of `s` up and letters of `t` down in one array of 26 counters; the strings are anagrams exactly when every counter ends at zero.

**Complexity:** time `O(n)`, space `O(1)`.

## Layer 3 - Going deeper (experienced)

- For Unicode input use a hash map keyed by code point (and decide whether to normalise composed characters first).
- The 26-counter vector is also a hashable signature: that is the key idea in Group Anagrams.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
