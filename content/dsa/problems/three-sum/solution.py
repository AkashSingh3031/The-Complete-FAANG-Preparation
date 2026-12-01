"""3Sum
https://leetcode.com/problems/3sum/
Time: O(n^2)   Space: O(1) extra
"""
import sys


def solve(nums):
    nums.sort()
    ans = []
    n = len(nums)
    for i in range(n - 2):
        if nums[i] > 0:
            break
        if i > 0 and nums[i] == nums[i - 1]:  # skip duplicate first element
            continue
        lo, hi = i + 1, n - 1
        while lo < hi:
            total = nums[i] + nums[lo] + nums[hi]
            if total < 0:
                lo += 1
            elif total > 0:
                hi -= 1
            else:
                ans.append([nums[i], nums[lo], nums[hi]])
                lo += 1
                hi -= 1
                while lo < hi and nums[lo] == nums[lo - 1]:
                    lo += 1
                while lo < hi and nums[hi] == nums[hi + 1]:
                    hi -= 1
    return ans


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    ans = solve(a0)
    for row in ans:
        print(" ".join(map(str, row)))


if __name__ == "__main__":
    main()
