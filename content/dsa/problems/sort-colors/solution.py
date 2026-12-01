"""Sort Colors (Dutch National Flag)
https://leetcode.com/problems/sort-colors/
Time: O(n)   Space: O(1)
"""
import sys


def solve(nums):
    low, mid, high = 0, 0, len(nums) - 1
    while mid <= high:
        if nums[mid] == 0:
            nums[low], nums[mid] = nums[mid], nums[low]
            low += 1
            mid += 1
        elif nums[mid] == 1:
            mid += 1
        else:
            nums[mid], nums[high] = nums[high], nums[mid]
            high -= 1
    return nums


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    ans = solve(a0)
    print(" ".join(map(str, ans)))


if __name__ == "__main__":
    main()
