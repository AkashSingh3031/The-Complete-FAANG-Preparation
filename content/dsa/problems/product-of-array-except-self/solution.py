"""Product of Array Except Self
https://leetcode.com/problems/product-of-array-except-self/
Time: O(n)   Space: O(1) extra
"""
import sys


def solve(nums):
    n = len(nums)
    ans = [1] * n
    for i in range(1, n):  # prefix products
        ans[i] = ans[i - 1] * nums[i - 1]
    suffix = 1
    for i in range(n - 1, -1, -1):
        ans[i] *= suffix
        suffix *= nums[i]
    return ans


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    ans = solve(a0)
    print(" ".join(map(str, ans)))


if __name__ == "__main__":
    main()
