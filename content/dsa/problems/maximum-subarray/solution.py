"""Maximum Subarray (Kadane's Algorithm)
https://leetcode.com/problems/maximum-subarray/
Time: O(n)   Space: O(1)
"""
import sys


def solve(nums):
    cur = best = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)
        best = max(best, cur)
    return best


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    ans = solve(a0)
    print(ans)


if __name__ == "__main__":
    main()
