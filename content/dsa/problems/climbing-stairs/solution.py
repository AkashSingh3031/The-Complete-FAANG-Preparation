"""Climbing Stairs
https://leetcode.com/problems/climbing-stairs/
Time: O(n)   Space: O(1)
"""
import sys


def solve(n):
    prev, cur = 1, 1  # ways(0), ways(1)
    for _ in range(2, n + 1):
        prev, cur = cur, prev + cur
    return cur


def main():
    a0 = int(sys.stdin.readline())
    ans = solve(a0)
    print(ans)


if __name__ == "__main__":
    main()
