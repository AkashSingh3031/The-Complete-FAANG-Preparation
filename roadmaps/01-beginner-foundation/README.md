# Roadmap 1 - Beginner / Foundation

**For:** students, first-time coders and anyone with 0-1 years of experience.
**Outcome:** you can write correct programs in one language, reason about how fast they run, solve easy problems on your own and show two small projects on GitHub.
**Time:** about 12 weeks at 8-10 hours a week. Go slower if you need to; do not skip the exit checks.

```mermaid
flowchart LR
    A["Weeks 1-2<br/>Language basics"] --> B["Week 3<br/>Complexity"]
    B --> C["Week 4<br/>Recursion"]
    C --> D["Weeks 5-9<br/>Core DSA"]
    D --> E["Week 10<br/>Git and GitHub"]
    E --> F["Weeks 11-12<br/>First projects"]
```

## Self-check: is this the right roadmap?

Start here if you answer "no" to any of these:

- Can you write a function that reverses an array in place, without looking anything up?
- Can you say why binary search is `O(log n)` and a nested loop over an array is `O(n^2)`?
- Can you trace a recursive function by hand and say when it stops?
- Have you pushed code to GitHub and opened a pull request?

If all four are "yes", go to the [intermediate roadmap](../02-intermediate-sde/README.md).

## The track

| Weeks | Topic | Study | Practise | You are done when |
|---|---|---|---|---|
| 1-2 | Language basics | [Language basics](language-basics.md) | [MCQs for your language](../../content/cs-fundamentals/mcqs/README.md); HackerRank language tracks in [`competitive-programming/hackerrank`](../../content/competitive-programming/hackerrank/README.md) | You can write loops, functions and use the standard list / map types without help |
| 3 | Complexity | [Complexity visual guide](complexity-visual-guide.md) | Classify 20 snippets by reading them | You can state the time and space complexity of code you write |
| 4 | Recursion | [Recursion intuition](recursion-intuition.md) | [`03-recursion`](../../content/dsa/foundation/data-structures/03-recursion) | You can write factorial, power, and "all subsets" recursively and draw their call trees |
| 5 | Arrays and strings | [`01-array`](../../content/dsa/foundation/data-structures/01-array), [`04-strings`](../../content/dsa/foundation/data-structures/04-strings) | [Two Sum](../../content/dsa/problems/two-sum/problem.md), [Best Time to Buy and Sell Stock](../../content/dsa/problems/best-time-to-buy-and-sell-stock/problem.md), [Maximum Subarray](../../content/dsa/problems/maximum-subarray/problem.md), [Sort Colors](../../content/dsa/problems/sort-colors/problem.md) | You solve an unseen easy array problem in 20 minutes |
| 6 | Searching and sorting | [Searching explained](../../content/dsa/foundation/algorithms/01-searching-algorithms/searching-algorithms-explanations.md), [Sorting explained](../../content/dsa/foundation/algorithms/02-sorting-algorithms/sorting-algorithms-explanations.md) | [Binary Search](../../content/dsa/problems/binary-search/problem.md); implement insertion sort and merge sort from memory | You can write binary search with no off-by-one errors |
| 7 | Hashing | [`05-hashing`](../../content/dsa/foundation/data-structures/05-hashing) | [Contains Duplicate](../../content/dsa/problems/contains-duplicate/problem.md), [Valid Anagram](../../content/dsa/problems/valid-anagram/problem.md) | You reach for a hash map when a problem says "have I seen this before?" |
| 8 | Linked lists, stacks, queues | [`06-linked-list`](../../content/dsa/foundation/data-structures/06-linked-list), [`09-stack`](../../content/dsa/foundation/data-structures/09-stack), [`10-queue`](../../content/dsa/foundation/data-structures/10-queue) | [Reverse Linked List](../../content/dsa/problems/reverse-linked-list/problem.md), [Merge Two Sorted Lists](../../content/dsa/problems/merge-two-sorted-lists/problem.md), [Valid Parentheses](../../content/dsa/problems/valid-parentheses/problem.md) | You can reverse a list on paper with three pointers |
| 9 | Trees and a first look at DP | [`12-tree`](../../content/dsa/foundation/data-structures/12-tree), [`13-binary-search-tree`](../../content/dsa/foundation/data-structures/13-binary-search-tree) | [Maximum Depth of Binary Tree](../../content/dsa/problems/maximum-depth-of-binary-tree/problem.md), [Invert Binary Tree](../../content/dsa/problems/invert-binary-tree/problem.md), [Climbing Stairs](../../content/dsa/problems/climbing-stairs/problem.md) | You can write the three depth-first traversals and explain why Climbing Stairs is Fibonacci |
| 10 | Git and GitHub | [Git basics](git-basics.md) | Put your solutions in your own repository; open one pull request | Your work is on GitHub with meaningful commits |
| 11-12 | First projects | [First portfolio projects](first-portfolio-projects.md) | Build two projects from the list | Each project has a README, runs from a clean clone and is linked on your profile |

## How to study a problem

1. Read the statement and write two examples of your own, including one edge case (empty input, one element, duplicates).
2. Say a brute-force idea out loud, even if it is slow. Every flagship problem's "Layer 1" does this for you; read it only after you have tried.
3. Write the code without running it. Trace it by hand on your examples.
4. Run it against the tests: `python3 solution.py < input.txt`, or compare with `tests.json`.
5. Read "Layer 2" and rewrite your solution if the optimal idea is different.
6. Two days later, solve it again from a blank file. This step is the one that makes it stick.

## Weekly rhythm

| Day | Activity |
|---|---|
| 1-2 | Study the topic notes; type out every example yourself |
| 3-5 | Solve 2-3 problems a day; struggle for 25 minutes before looking at a solution |
| 6 | Re-solve the problems you needed help with |
| 7 | Rest, or write a short note on what you learned |

## Common beginner mistakes

- **Reading solutions instead of writing them.** Understanding a solution and producing one are different skills.
- **Learning three languages at once.** Pick one (C++, Java or Python) and stay with it until the end of this roadmap.
- **Skipping complexity.** If you cannot say how fast your code is, you cannot compare two solutions.
- **Solving only easy problems you already know.** Progress comes from problems that are slightly too hard.
- **No revision.** A problem solved once is forgotten in two weeks.

## Exit criteria

Move to the [intermediate roadmap](../02-intermediate-sde/README.md) when you can:

- [ ] Solve an unseen easy problem in about 20 minutes and explain its complexity.
- [ ] Implement from memory: binary search, one `O(n log n)` sort, a linked-list reversal, a stack-based bracket matcher, and a tree traversal.
- [ ] Solve all 13 beginner problems in [`content/dsa/problems`](../../content/dsa/problems/README.md) without looking at the solutions.
- [ ] Show two projects on GitHub, each with a README and a history of small commits.
