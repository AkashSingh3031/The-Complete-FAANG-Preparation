# Group Anagrams

**Level:** intermediate · **Topics:** string, hash-map, sorting · **Sheets:** blind-75, neetcode-150 · [Original problem](https://leetcode.com/problems/group-anagrams/)

## Problem

Group the given words so that words which are anagrams of each other are together.

### Input / output format (used by `tests.json`)

Line 1: the words (space-separated, lowercase). Output: one group per line. Words inside a group are sorted, and groups are sorted by their first word, so the output is unique.

Example input:

```text
eat tea tan ate nat bat
```

Example output:

```text
ate eat tea
bat
nat tan
```

## Layer 1 - Intuition (beginner)

Compare every pair of words with an anagram check and merge them into groups: `O(n^2 * k)`.

## Layer 2 - Optimal approach (intermediate)

All anagrams share the same sorted spelling. Use the sorted word as a hash-map key and append each word to its key's list.

**Complexity:** time `O(n * k log k)`, space `O(n * k)`.

## Layer 3 - Going deeper (experienced)

- A 26-count tuple as the key removes the `log k` factor (`O(n * k)`).
- At scale this is a group-by-key job: the signature is the shuffle key in MapReduce/Spark.
- LeetCode accepts any order; this repository fixes an order so that the tests are deterministic.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
