"""Two Sum
https://leetcode.com/problems/two-sum/
Time: O(n)   Space: O(n)
"""
import sys


def solve(nums, target):
    seen = {}  # value -> index
    for i, x in enumerate(nums):
        if target - x in seen:
            return [seen[target - x], i]
        seen[x] = i
    return []


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    a1 = int(sys.stdin.readline())
    ans = solve(a0, a1)
    print(" ".join(map(str, ans)))


if __name__ == "__main__":
    main()
