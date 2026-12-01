# Longest Palindromic Substring

**Level:** intermediate · **Topics:** string, two-pointers, dynamic-programming · **Sheets:** blind-75, neetcode-150, babbar-450 · [Original problem](https://leetcode.com/problems/longest-palindromic-substring/)

## Problem

Return the longest substring of `s` that reads the same forwards and backwards.

### Input / output format (used by `tests.json`)

Line 1: `s` (non-empty). Output: the longest palindromic substring; if several have the same length, the one that starts first.

Example input:

```text
babad
```

Example output:

```text
bab
```

## Layer 1 - Intuition (beginner)

Check every substring with a palindrome test: `O(n^3)`.

## Layer 2 - Optimal approach (intermediate)

Every palindrome has a centre: a single character (odd length) or the gap between two characters (even length). For each of the `2n - 1` centres, expand outward while the two ends match and keep the longest span. Updating only on a strictly longer span keeps the earliest answer on ties.

**Complexity:** time `O(n^2)`, space `O(1)`.

## Layer 3 - Going deeper (experienced)

- Manacher's algorithm reuses previously computed spans to reach `O(n)`.
- The `dp[i][j]` formulation costs `O(n^2)` memory but extends to counting palindromic substrings and to palindrome partitioning.
- Longest palindromic *subsequence* is a different problem (LCS of the string with its reverse).

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
