"""Number of Islands
https://leetcode.com/problems/number-of-islands/
Time: O(rows * cols)   Space: O(rows * cols)
"""
import sys
from collections import deque


def solve(rows_in):
    grid = [list(row) for row in rows_in]
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    islands = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "1":
                continue
            islands += 1
            queue = deque([(r, c)])
            grid[r][c] = "0"  # mark visited
            while queue:
                cr, cc = queue.popleft()
                for nr, nc in ((cr + 1, cc), (cr - 1, cc), (cr, cc + 1), (cr, cc - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1":
                        grid[nr][nc] = "0"
                        queue.append((nr, nc))
    return islands


def main():
    a0 = [sys.stdin.readline().rstrip("\r\n") for _ in range(int(sys.stdin.readline()))]
    ans = solve(a0)
    print(ans)


if __name__ == "__main__":
    main()
