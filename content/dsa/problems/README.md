# Flagship DSA Problems

Each folder is one problem in a fixed layout: `meta.yaml` (level, topics, sheets), a layered
`problem.md`, `tests.json`, and verified solutions in C++, Python and Java. Every solution is a
complete program (stdin -> stdout) and is built and run against `tests.json` by
`python scripts/verify_all.py --lang problems`.

**31 problems** so far, drawn from Blind 75, NeetCode 150, Striver SDE Sheet and Love Babbar 450.
The folders are generated from `scripts/problem_defs.py` by `scripts/gen_problems.py`; edit the
definitions, not the generated files.

## Beginner

| Problem | Topics | Sheets | Time | Space |
|---|---|---|---|---|
| [Two Sum](two-sum/problem.md) | array, hash-map | blind-75, neetcode-150, striver-sde | `O(n)` | `O(n)` |
| [Best Time to Buy and Sell Stock](best-time-to-buy-and-sell-stock/problem.md) | array, greedy | blind-75, neetcode-150, striver-sde, babbar-450 | `O(n)` | `O(1)` |
| [Contains Duplicate](contains-duplicate/problem.md) | array, hash-set | blind-75, neetcode-150 | `O(n)` | `O(n)` |
| [Valid Anagram](valid-anagram/problem.md) | string, hash-map | blind-75, neetcode-150 | `O(n)` | `O(1)` |
| [Valid Parentheses](valid-parentheses/problem.md) | string, stack | blind-75, neetcode-150, striver-sde, babbar-450 | `O(n)` | `O(n)` |
| [Maximum Subarray (Kadane's Algorithm)](maximum-subarray/problem.md) | array, dynamic-programming | blind-75, neetcode-150, striver-sde, babbar-450 | `O(n)` | `O(1)` |
| [Sort Colors (Dutch National Flag)](sort-colors/problem.md) | array, two-pointers | neetcode-150, striver-sde, babbar-450 | `O(n)` | `O(1)` |
| [Binary Search](binary-search/problem.md) | array, binary-search | neetcode-150 | `O(log n)` | `O(1)` |
| [Reverse Linked List](reverse-linked-list/problem.md) | linked-list | blind-75, neetcode-150, striver-sde, babbar-450 | `O(n)` | `O(1)` |
| [Merge Two Sorted Lists](merge-two-sorted-lists/problem.md) | linked-list, two-pointers | blind-75, neetcode-150, striver-sde | `O(n + m)` | `O(1)` |
| [Maximum Depth of Binary Tree](maximum-depth-of-binary-tree/problem.md) | tree, dfs, bfs | blind-75, neetcode-150, striver-sde, babbar-450 | `O(n)` | `O(h)` |
| [Invert Binary Tree](invert-binary-tree/problem.md) | tree, dfs | blind-75, neetcode-150, babbar-450 | `O(n)` | `O(h)` |
| [Climbing Stairs](climbing-stairs/problem.md) | dynamic-programming, math | blind-75, neetcode-150 | `O(n)` | `O(1)` |

## Intermediate

| Problem | Topics | Sheets | Time | Space |
|---|---|---|---|---|
| [Product of Array Except Self](product-of-array-except-self/problem.md) | array, prefix-sum | blind-75, neetcode-150 | `O(n)` | `O(1) extra` |
| [Group Anagrams](group-anagrams/problem.md) | string, hash-map, sorting | blind-75, neetcode-150 | `O(n * k log k)` | `O(n * k)` |
| [Top K Frequent Elements](top-k-frequent-elements/problem.md) | array, hash-map, bucket-sort, heap | blind-75, neetcode-150 | `O(n)` | `O(n)` |
| [Search in Rotated Sorted Array](search-in-rotated-sorted-array/problem.md) | array, binary-search | blind-75, neetcode-150, striver-sde, babbar-450 | `O(log n)` | `O(1)` |
| [Find Minimum in Rotated Sorted Array](find-minimum-in-rotated-sorted-array/problem.md) | array, binary-search | blind-75, neetcode-150 | `O(log n)` | `O(1)` |
| [3Sum](three-sum/problem.md) | array, two-pointers, sorting | blind-75, neetcode-150, striver-sde, babbar-450 | `O(n^2)` | `O(1) extra` |
| [Container With Most Water](container-with-most-water/problem.md) | array, two-pointers, greedy | blind-75, neetcode-150 | `O(n)` | `O(1)` |
| [Longest Substring Without Repeating Characters](longest-substring-without-repeating-characters/problem.md) | string, sliding-window, hash-map | blind-75, neetcode-150, striver-sde | `O(n)` | `O(min(n, alphabet))` |
| [Merge Intervals](merge-intervals/problem.md) | array, sorting, intervals | blind-75, neetcode-150, striver-sde, babbar-450 | `O(n log n)` | `O(n)` |
| [House Robber](house-robber/problem.md) | dynamic-programming, array | blind-75, neetcode-150 | `O(n)` | `O(1)` |
| [Coin Change](coin-change/problem.md) | dynamic-programming | blind-75, neetcode-150, babbar-450 | `O(amount * coins)` | `O(amount)` |
| [Longest Increasing Subsequence](longest-increasing-subsequence/problem.md) | dynamic-programming, binary-search | blind-75, neetcode-150, striver-sde, babbar-450 | `O(n log n)` | `O(n)` |
| [Word Break](word-break/problem.md) | dynamic-programming, string, hash-set | blind-75, neetcode-150, striver-sde, babbar-450 | `O(n^2) substring checks` | `O(n + dictionary)` |
| [Longest Palindromic Substring](longest-palindromic-substring/problem.md) | string, two-pointers, dynamic-programming | blind-75, neetcode-150, babbar-450 | `O(n^2)` | `O(1)` |
| [Number of Islands](number-of-islands/problem.md) | graph, dfs, bfs, matrix | blind-75, neetcode-150, striver-sde | `O(rows * cols)` | `O(rows * cols)` |
| [Course Schedule](course-schedule/problem.md) | graph, topological-sort, bfs | blind-75, neetcode-150 | `O(V + E)` | `O(V + E)` |

## Experienced

| Problem | Topics | Sheets | Time | Space |
|---|---|---|---|---|
| [Trapping Rain Water](trapping-rain-water/problem.md) | array, two-pointers, stack | neetcode-150, striver-sde, babbar-450 | `O(n)` | `O(1)` |
| [Median of Two Sorted Arrays](median-of-two-sorted-arrays/problem.md) | array, binary-search, divide-and-conquer | neetcode-150, striver-sde, babbar-450 | `O(log(min(m, n)))` | `O(1)` |
