"""Binary Search
https://leetcode.com/problems/binary-search/
Time: O(log n)   Space: O(1)
"""
import sys


def solve(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = lo + (hi - lo) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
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
