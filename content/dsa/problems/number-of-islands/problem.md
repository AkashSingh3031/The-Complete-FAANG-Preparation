# Number of Islands

**Level:** intermediate · **Topics:** graph, dfs, bfs, matrix · **Sheets:** blind-75, neetcode-150, striver-sde · [Original problem](https://leetcode.com/problems/number-of-islands/)

## Problem

Count the islands in a grid. An island is a group of land cells connected horizontally or vertically.

### Input / output format (used by `tests.json`)

Line 1: the number of rows `r`. Next `r` lines: strings of `1` (land) and `0` (water). Output: the number of islands.

Example input:

```text
4
11110
11010
11000
00000
```

Example output:

```text
1
```

## Layer 1 - Intuition (beginner)

Every land cell belongs to exactly one island. If, on finding a land cell, you could mark its whole island as counted, then the number of times you start a new marking is the answer.

## Layer 2 - Optimal approach (intermediate)

Scan all cells. On an unvisited land cell, increment the count and flood-fill from it (BFS or DFS over the four neighbours), turning visited land into water so it is never counted again. The reference solutions use an explicit queue (BFS) so that a very large island cannot overflow the call stack.

**Complexity:** time `O(rows * cols)`, space `O(rows * cols)`.

## Layer 3 - Going deeper (experienced)

- Union-Find solves the same problem and also supports the online version (cells turning into land one at a time).
- If the grid must not be modified, use a separate visited matrix.
- For grids that do not fit in memory, process row by row with Union-Find over the boundary row.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
