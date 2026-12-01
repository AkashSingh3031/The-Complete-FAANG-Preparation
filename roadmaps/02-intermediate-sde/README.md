# Roadmap 2 - Intermediate / Job-Ready SDE

**For:** SDE-1 and SDE-2 candidates with 1-3 years of experience, and strong final-year students who have finished the [beginner roadmap](../01-beginner-foundation/README.md).
**Outcome:** you can clear a full interview loop: two coding rounds, a CS-fundamentals round, a low-level-design (machine coding) round and a behavioral round.
**Time:** about 14 weeks at 10-12 hours a week.

```mermaid
flowchart LR
    A["Weeks 1-6<br/>Pattern-based DSA"] --> B["Weeks 7-9<br/>Sheets and timed practice"]
    B --> C["Weeks 10-11<br/>CS fundamentals"]
    C --> D["Weeks 12-13<br/>LLD machine coding"]
    D --> E["Week 14<br/>Projects, behavioral, mocks"]
    C -. "30 min a day from week 1" .-> A
```

## What each round tests

| Round | Typical length | What gets you a "hire" | Prepare with |
|---|---|---|---|
| Coding (x2) | 45-60 min | A correct, optimal solution, explained as you go, with tested edge cases and stated complexity | Tracks 1 and 2 |
| CS fundamentals | 30-45 min, or mixed into other rounds | Precise definitions, trade-offs, and being able to go one level deeper when asked "why" | Track 3 |
| LLD / machine coding | 60-90 min | A working, extensible design: clear entities, sensible patterns, clean code | Track 4 |
| Project deep-dive | 20-30 min | You can explain decisions, trade-offs and what you would change | Track 5 |
| Behavioral | 30-45 min | Specific stories with your own actions and measurable results | Track 6 |

## Track 1 - Pattern-based DSA (weeks 1-6)

Stop solving problems in random order. Learn one pattern, solve 5-8 problems with it, then move on. Start from the [pattern index](../../content/dsa/patterns/README.md).

| Week | Patterns | Flagship problems (tested C++ / Python / Java) | More practice |
|---|---|---|---|
| 1 | Hashing, prefix and suffix | [Group Anagrams](../../content/dsa/problems/group-anagrams/problem.md), [Top K Frequent Elements](../../content/dsa/problems/top-k-frequent-elements/problem.md), [Product of Array Except Self](../../content/dsa/problems/product-of-array-except-self/problem.md) | [`05-hashing`](../../content/dsa/foundation/data-structures/05-hashing) |
| 2 | Two pointers, sliding window | [3Sum](../../content/dsa/problems/three-sum/problem.md), [Container With Most Water](../../content/dsa/problems/container-with-most-water/problem.md), [Longest Substring Without Repeating Characters](../../content/dsa/problems/longest-substring-without-repeating-characters/problem.md) | [`04-strings`](../../content/dsa/foundation/data-structures/04-strings) |
| 3 | Binary search, including on rotated arrays | [Search in Rotated Sorted Array](../../content/dsa/problems/search-in-rotated-sorted-array/problem.md), [Find Minimum in Rotated Sorted Array](../../content/dsa/problems/find-minimum-in-rotated-sorted-array/problem.md) | [`01-searching-algorithms`](../../content/dsa/foundation/algorithms/01-searching-algorithms) |
| 4 | Intervals, linked lists, stacks, heaps | [Merge Intervals](../../content/dsa/problems/merge-intervals/problem.md) | [`06-linked-list`](../../content/dsa/foundation/data-structures/06-linked-list), [`09-stack`](../../content/dsa/foundation/data-structures/09-stack), [`14-heap`](../../content/dsa/foundation/data-structures/14-heap) |
| 5 | Trees and graphs (BFS, DFS, topological sort) | [Number of Islands](../../content/dsa/problems/number-of-islands/problem.md), [Course Schedule](../../content/dsa/problems/course-schedule/problem.md) | [`12-tree`](../../content/dsa/foundation/data-structures/12-tree), [`15-graph`](../../content/dsa/foundation/data-structures/15-graph) |
| 6 | Dynamic programming, backtracking | [House Robber](../../content/dsa/problems/house-robber/problem.md), [Coin Change](../../content/dsa/problems/coin-change/problem.md), [Longest Increasing Subsequence](../../content/dsa/problems/longest-increasing-subsequence/problem.md), [Word Break](../../content/dsa/problems/word-break/problem.md), [Longest Palindromic Substring](../../content/dsa/problems/longest-palindromic-substring/problem.md) | [`07-dynamic-programming`](../../content/dsa/foundation/algorithms/07-dynamic-programming), [`09-backtracking`](../../content/dsa/foundation/algorithms/09-backtracking) |

For every problem, read Layer 2 ("optimal approach") and Layer 3 ("going deeper") of its `problem.md` after solving it; Layer 3 contains the follow-up questions interviewers ask.

## Track 2 - Sheets and timed practice (weeks 7-9)

Choose **one** sheet and finish it. Switching between sheets is the most common way to waste a month.

| Sheet | Size | Choose it if | In this repository |
|---|---|---|---|
| Blind 75 | 75 | You have 4-6 weeks and want maximum coverage per problem | [Progress and links](../../content/dsa/sheets/blind-75-neetcode-150/README.md) |
| NeetCode 150 | 150 | You have 8+ weeks; it is Blind 75 plus more practice per pattern | [Progress and links](../../content/dsa/sheets/blind-75-neetcode-150/README.md) |
| Striver SDE sheet | about 190 | You are targeting Indian product companies and want day-wise structure | [`striver-sde-sheet`](../../content/dsa/sheets/striver-sde-sheet/README.md) |
| Love Babbar 450 | 450 | You have several months and want breadth | [`love-babbar-450`](../../content/dsa/sheets/love-babbar-450/README.md) |

Only part of each sheet has been standardized with tests in this repository so far; the sheet pages show exactly which problems. Solutions for many others exist under [`competitive-programming/leetcode`](../../content/competitive-programming/leetcode/README.md) but are compile-checked only.

**Timed practice from week 7:** two problems in 60 minutes, three times a week, talking aloud. Use this split per problem:

| Minutes | Do |
|---|---|
| 0-5 | Restate the problem, ask clarifying questions, write two examples |
| 5-10 | Say the brute force and its complexity, then the optimised idea |
| 10-25 | Code it, narrating |
| 25-30 | Trace an example, test edge cases, state time and space complexity |

## Track 3 - CS fundamentals (weeks 10-11, plus 30 minutes a day)

Each page has diagrams, comparison tables and a Top 25 question set with what a strong answer contains.

| Subject | Notes | Must be able to explain |
|---|---|---|
| Operating systems | [Operating systems](../../content/cs-fundamentals/operating-systems/README.md) | Process vs thread, scheduling, deadlock conditions, paging and virtual memory, mutex vs semaphore |
| DBMS and SQL | [DBMS](../../content/cs-fundamentals/dbms-and-sql/README.md), [SQL notes](../../content/cs-fundamentals/dbms-and-sql/sql/README.md), [runnable SQL practice set](../../content/cs-fundamentals/dbms-and-sql/sql/practice/README.md) | ACID, isolation levels, indexing, normalization; write joins, `GROUP BY`, window functions |
| Computer networks | [Computer networks](../../content/cs-fundamentals/computer-networks/README.md) | What happens when you type a URL, TCP vs UDP, the TCP handshake, HTTP versions, TLS, DNS |
| OOP and concurrency | [OOP and concurrency](../../content/cs-fundamentals/oops-and-concurrency/README.md) | The four pillars with examples, SOLID, common design patterns, race conditions and locks |

Quick revision: [MCQs by subject](../../content/cs-fundamentals/mcqs/README.md).

## Track 4 - LLD and machine coding (weeks 12-13)

Start with the [LLD index](../../content/system-design/lld-machine-coding/README.md). Each design ships with code and unit tests you can run and extend.

| Order | Design | Why this one |
|---|---|---|
| 1 | [LRU cache](../../content/system-design/lld-machine-coding/lru-cache/README.md) | Data-structure design; asked in coding rounds too |
| 2 | [Parking lot](../../content/system-design/lld-machine-coding/parking-lot/README.md) | The classic entity-modelling question; Strategy pattern |
| 3 | [Rate limiter](../../content/system-design/lld-machine-coding/rate-limiter/README.md) | Algorithms behind a common interface; bridges to HLD |
| 4 | [Splitwise](../../content/system-design/lld-machine-coding/splitwise/README.md) | Money handling, validation, a graph-simplification algorithm |
| 5 | [Elevator](../../content/system-design/lld-machine-coding/elevator/README.md) | State machines and scheduling |

Method: read only the requirements, design and code it yourself in 75 minutes, **then** compare with the reference and run its tests against your understanding. Read [System design: start here](../../content/system-design/README.md) for the general framework.

## Track 5 - Projects (ongoing)

One substantial project you can discuss for 20 minutes beats five tutorial clones. Use the [project blueprints](project-blueprints.md): web, mobile, AI/ML and blockchain, each with scope, architecture, milestones and the questions interviewers ask about it.

## Track 6 - Behavioral (week 14, start your story bank in week 1)

- [Behavioral index and preparation plan](../../content/behavioral-and-career/README.md)
- [STAR and CARL frameworks with example answers by level](../../content/behavioral-and-career/star-and-carl-frameworks.md)
- [Question bank](../../content/behavioral-and-career/question-bank.md)
- [Resume and ATS guide](../../content/behavioral-and-career/resume-ats-guide.md)

## Exit criteria

You are ready to interview, and to start the [experienced roadmap](../03-experienced-senior-ai/README.md), when you can:

- [ ] Solve two unseen medium problems in 60 minutes with correct complexity analysis, three sessions in a row.
- [ ] Finish one sheet, with every problem re-solved at least once from a blank file.
- [ ] Answer the Top 25 questions for all four CS subjects without notes.
- [ ] Design and code any of the five LLD problems in 75 minutes with passing tests.
- [ ] Explain one project end to end: architecture, a hard bug, a trade-off, and what you would redo.
- [ ] Tell 8 prepared stories covering ownership, conflict, failure and ambiguity.
