"""Trapping Rain Water
https://leetcode.com/problems/trapping-rain-water/
Time: O(n)   Space: O(1)
"""
import sys


def solve(height):
    lo, hi = 0, len(height) - 1
    left_max = right_max = water = 0
    while lo < hi:
        if height[lo] < height[hi]:
            left_max = max(left_max, height[lo])
            water += left_max - height[lo]
            lo += 1
        else:
            right_max = max(right_max, height[hi])
            water += right_max - height[hi]
            hi -= 1
    return water


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    ans = solve(a0)
    print(ans)


if __name__ == "__main__":
    main()
