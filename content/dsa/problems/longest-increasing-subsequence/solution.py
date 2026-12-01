"""Longest Increasing Subsequence
https://leetcode.com/problems/longest-increasing-subsequence/
Time: O(n log n)   Space: O(n)
"""
import sys
from bisect import bisect_left


def solve(nums):
    tails = []  # tails[k] = smallest tail of an increasing subsequence of length k+1
    for x in nums:
        i = bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return len(tails)


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    ans = solve(a0)
    print(ans)


if __name__ == "__main__":
    main()
