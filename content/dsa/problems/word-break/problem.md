# Word Break

**Level:** intermediate · **Topics:** dynamic-programming, string, hash-set · **Sheets:** blind-75, neetcode-150, striver-sde, babbar-450 · [Original problem](https://leetcode.com/problems/word-break/)

## Problem

Return `true` if `s` can be split into a sequence of one or more dictionary words. Words may be reused.

### Input / output format (used by `tests.json`)

Line 1: `s`. Line 2: the dictionary words (space-separated). Output: `true` or `false`.

Example input:

```text
leetcode
leet code
```

Example output:

```text
true
```

## Layer 1 - Intuition (beginner)

Try every prefix that is a word and recurse on the rest. Without memoisation this is exponential (think of `aaaa...ab` with words `a`, `aa`, `aaa`).

## Layer 2 - Optimal approach (intermediate)

`dp[i]` is true when the first `i` characters can be segmented; `dp[0]` is true (empty prefix). For each `i`, look for a split point `j < i` with `dp[j]` true and `s[j..i)` in the dictionary. Only split points within the longest word length need checking.

**Complexity:** time `O(n^2) substring checks`, space `O(n + dictionary)`.

## Layer 3 - Going deeper (experienced)

- A trie over the dictionary lets you extend all candidate words from a position in one walk.
- Returning every segmentation (Word Break II) can produce exponentially many answers; memoise per start index.
- Tokenisers for languages without spaces use the same DP with word probabilities (Viterbi).

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
