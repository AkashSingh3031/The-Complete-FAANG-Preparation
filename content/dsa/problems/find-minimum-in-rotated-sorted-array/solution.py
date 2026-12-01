"""Find Minimum in Rotated Sorted Array
https://leetcode.com/problems/find-minimum-in-rotated-sorted-array/
Time: O(log n)   Space: O(1)
"""
import sys


def solve(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if nums[mid] > nums[hi]:  # minimum is to the right of mid
            lo = mid + 1
        else:  # mid may be the minimum
            hi = mid
    return nums[lo]


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    ans = solve(a0)
    print(ans)


if __name__ == "__main__":
    main()
