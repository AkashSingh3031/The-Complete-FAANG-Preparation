"""Search in Rotated Sorted Array
https://leetcode.com/problems/search-in-rotated-sorted-array/
Time: O(log n)   Space: O(1)
"""
import sys


def solve(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = lo + (hi - lo) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:  # left half is sorted
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:  # right half is sorted
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    a1 = int(sys.stdin.readline())
    ans = solve(a0, a1)
    print(ans)


if __name__ == "__main__":
    main()
