# [AtCoder](https://atcoder.jp/)

AtCoder is a Japanese competitive-programming platform known for clean, mathematically
flavoured problems and very reliable tests. Statements are available in English.

No AtCoder solutions have been added to this repository yet. This page explains how the
platform is organised so you know where to start.

## Contest types

| Contest | Typical rating range | When | What to expect |
|---|---|---|---|
| **ABC** - AtCoder Beginner Contest | everyone below ~2000 | most Saturdays | 7 problems (A-G), 100 minutes. A-C are implementation and basic loops, D-E are standard algorithms (BFS, DP, prefix sums, binary search), F-G are harder |
| **ARC** - AtCoder Regular Contest | ~1200-2800 | roughly twice a month | fewer, harder problems with a strong ad-hoc / constructive flavour |
| **AGC** - AtCoder Grand Contest | 2000+ | a few times a year | very hard, proof-heavy problems |
| **AHC** - AtCoder Heuristic Contest | any | monthly | optimisation problems with no exact answer; score-based |

## How to practise

1. **Beginner (0-1 YOE):** solve problems A, B and C of recent ABCs until you can finish all three in under 30 minutes.
2. **Intermediate (1-3 YOE):** work through ABC problems D and E by topic. These map closely to interview topics: graphs, dynamic programming, greedy, binary search on the answer.
3. **Experienced:** the [Educational DP Contest](https://atcoder.jp/contests/dp) (26 problems, A-Z) is one of the best structured dynamic-programming sets anywhere; the [AtCoder Library Practice Contest](https://atcoder.jp/contests/practice2) covers data structures such as DSU, Fenwick tree, segment tree and max-flow.

## Useful links

- Contest archive: <https://atcoder.jp/contests/archive>
- Problem difficulty estimates and progress tracking: [AtCoder Problems](https://kenkoooo.com/atcoder/)
- Official C++ algorithm library (ACL): <https://github.com/atcoder/ac-library>

## Contributing a solution

Add files as `content/competitive-programming/atcoder/<contest-id>/<problem-letter>-<short-name>.<ext>`
(for example `abc300/c-cross.cpp`). Every C++ file must build with
`g++ -std=c++17` using standard headers only; `python scripts/verify_all.py` checks this.
