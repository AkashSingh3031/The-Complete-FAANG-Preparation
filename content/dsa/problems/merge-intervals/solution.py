"""Merge Intervals
https://leetcode.com/problems/merge-intervals/
Time: O(n log n)   Space: O(n)
"""
import sys


def solve(intervals):
    intervals.sort()
    merged = []
    for start, end in intervals:
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)  # overlaps: extend
        else:
            merged.append([start, end])
    return merged


def main():
    a0 = [list(map(int, sys.stdin.readline().split())) for _ in range(int(sys.stdin.readline()))]
    ans = solve(a0)
    for row in ans:
        print(" ".join(map(str, row)))


if __name__ == "__main__":
    main()
