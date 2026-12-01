# Pattern recognition

Use this table at stage 4 to form the *question* you ask, not to announce the answer. The "signal" column is what the learner should learn to notice.

| Signal in the problem | Likely pattern | Question that leads there | Catalog examples |
|---|---|---|---|
| "Have I seen this value before?", pairs that sum to a target, counting occurrences | Hash map / hash set | "What would you need to remember to avoid the inner loop?" | two-sum, contains-duplicate, valid-anagram, group-anagrams |
| Sorted array, or the order of elements does not matter and sorting is allowed; pairs or triples | Two pointers | "If you move the left pointer right, what happens to the sum?" | three-sum, container-with-most-water, sort-colors |
| Longest / shortest contiguous subarray or substring with a property | Sliding window | "When the window becomes invalid, what is the least you must remove?" | longest-substring-without-repeating-characters |
| Sorted input, or a yes/no question that flips once as a parameter grows | Binary search | "Which half can you discard after looking at the middle?" | binary-search, search-in-rotated-sorted-array, find-minimum-in-rotated-sorted-array, median-of-two-sorted-arrays |
| "Everything except index i", range sums | Prefix / suffix accumulation | "What is the answer for i in terms of what is left of it and right of it?" | product-of-array-except-self |
| Overlapping ranges, schedules | Sort then sweep | "After sorting by start, when do two neighbours overlap?" | merge-intervals |
| Matching pairs, "most recent unmatched", nearest greater/smaller | Stack | "Which opening bracket must close first?" | valid-parentheses |
| Top k, k-th largest, repeatedly taking the smallest | Heap or bucket counting | "Do you need the full sorted order, or only the top k?" | top-k-frequent-elements |
| Pointer rewiring, merging lists | Linked list with a dummy head, prev/cur/next | "What must you save before you overwrite `next`?" | reverse-linked-list, merge-two-sorted-lists |
| A tree question whose answer for a node depends on its children | Post-order DFS | "If you knew the answer for both subtrees, how would you combine them?" | maximum-depth-of-binary-tree, invert-binary-tree |
| Grid or network, connected regions, shortest number of steps | BFS / DFS flood fill | "After finding one land cell, how do you make sure its island is counted once?" | number-of-islands |
| Dependencies, ordering with prerequisites, cycle detection in a directed graph | Topological sort | "Which courses can you take right now, with nothing required?" | course-schedule |
| Count the ways, min/max cost, a choice at each step, overlapping sub-problems | Dynamic programming | "What is the last decision, and what smaller problem remains after it?" | climbing-stairs, house-robber, coin-change, longest-increasing-subsequence, word-break |
| Generate all combinations / permutations / subsets | Backtracking | "What are the choices at one position, and how do you undo one?" | (not yet in the catalog) |
| A local choice that can be proven never to hurt | Greedy | "Can moving the taller line ever help?" | best-time-to-buy-and-sell-stock, container-with-most-water |

## From constraint to target complexity

Ask the learner for the largest input size, then let them work backwards.

| Largest n | Complexity that is usually fast enough |
|---|---|
| about 20 | `O(2^n)` |
| about 500 | `O(n^3)` |
| about 5,000 | `O(n^2)` |
| 10^5 to 10^6 | `O(n log n)` or `O(n)` |
| 10^9 or more | `O(log n)` or `O(1)` |

This is a rule of thumb; constant factors and language matter.

## Traps to probe at stage 7

| Trap | Probe |
|---|---|
| Empty input, single element | "What does your code return for an empty array?" |
| Duplicates | "What if every value is the same?" |
| Integer overflow in C++ / Java | "How large can the sum get?" |
| Off-by-one in binary search | "Trace it on a one-element array." |
| Mutating the input | "Is the caller allowed to see the array change?" |
| Greedy that is not actually correct | "Can you find an input where the greedy choice loses?" (coin-change with coins 1, 3, 4 and amount 6) |
