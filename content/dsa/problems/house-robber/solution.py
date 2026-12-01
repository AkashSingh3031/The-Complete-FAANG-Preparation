"""House Robber
https://leetcode.com/problems/house-robber/
Time: O(n)   Space: O(1)
"""
import sys


def solve(nums):
    two_back, one_back = 0, 0  # best up to i-2, best up to i-1
    for x in nums:
        two_back, one_back = one_back, max(one_back, two_back + x)
    return one_back


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    ans = solve(a0)
    print(ans)


if __name__ == "__main__":
    main()
