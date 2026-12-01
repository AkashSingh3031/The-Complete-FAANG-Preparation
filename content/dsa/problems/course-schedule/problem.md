# Course Schedule

**Level:** intermediate · **Topics:** graph, topological-sort, bfs · **Sheets:** blind-75, neetcode-150 · [Original problem](https://leetcode.com/problems/course-schedule/)

## Problem

There are `numCourses` courses labelled `0..numCourses-1` and a list of prerequisite pairs. Decide whether it is possible to finish all courses, i.e. whether the prerequisite graph has no cycle.

### Input / output format (used by `tests.json`)

Line 1: `numCourses`. Line 2: the number of prerequisite pairs `p`. Next `p` lines: `a b`, meaning course `b` must be taken before course `a`. Output: `true` if all courses can be finished.

Example input:

```text
2
1
1 0
```

Example output:

```text
true
```

## Layer 1 - Intuition (beginner)

You can take a course once all its prerequisites are done. Courses with no prerequisites can be taken immediately; taking them may unlock others. If you get stuck with courses remaining, they depend on each other in a cycle.

## Layer 2 - Optimal approach (intermediate)

Kahn's algorithm. Build the graph `b -> a` and count incoming edges (in-degree) for every course. Put all courses with in-degree 0 in a queue. Repeatedly remove a course, count it, and decrement the in-degree of the courses it unlocks, queueing any that reach 0. All courses can be finished exactly when the number removed equals `numCourses`.

**Complexity:** time `O(V + E)`, space `O(V + E)`.

## Layer 3 - Going deeper (experienced)

- DFS with three colours (unvisited / in progress / done) detects a back edge and is the usual alternative; it also yields a topological order in reverse finishing order.
- The order of removal is a valid schedule (Course Schedule II). Using a priority queue gives the lexicographically smallest one.
- Build systems, package managers and spreadsheet recalculation are all topological sorts with cycle detection.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
