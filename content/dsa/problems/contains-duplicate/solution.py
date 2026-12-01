"""Contains Duplicate
https://leetcode.com/problems/contains-duplicate/
Time: O(n)   Space: O(n)
"""
import sys


def solve(nums):
    seen = set()
    for x in nums:
        if x in seen:
            return True
        seen.add(x)
    return False


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    ans = solve(a0)
    print("true" if ans else "false")


if __name__ == "__main__":
    main()
