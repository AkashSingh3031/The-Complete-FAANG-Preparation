"""Container With Most Water
https://leetcode.com/problems/container-with-most-water/
Time: O(n)   Space: O(1)
"""
import sys


def solve(height):
    lo, hi = 0, len(height) - 1
    best = 0
    while lo < hi:
        best = max(best, (hi - lo) * min(height[lo], height[hi]))
        if height[lo] < height[hi]:  # the shorter line limits the area
            lo += 1
        else:
            hi -= 1
    return best


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    ans = solve(a0)
    print(ans)


if __name__ == "__main__":
    main()
