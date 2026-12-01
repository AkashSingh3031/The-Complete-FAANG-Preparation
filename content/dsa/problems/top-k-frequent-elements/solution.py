"""Top K Frequent Elements
https://leetcode.com/problems/top-k-frequent-elements/
Time: O(n)   Space: O(n)
"""
import sys


def solve(nums, k):
    count = {}
    for x in nums:
        count[x] = count.get(x, 0) + 1
    bucket = [[] for _ in range(len(nums) + 1)]  # bucket[c] = values that occur c times
    for value, c in count.items():
        bucket[c].append(value)
    ans = []
    for c in range(len(nums), 0, -1):
        for value in bucket[c]:
            if len(ans) < k:
                ans.append(value)
    return sorted(ans)  # canonical order for testing


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    a1 = int(sys.stdin.readline())
    ans = solve(a0, a1)
    print(" ".join(map(str, ans)))


if __name__ == "__main__":
    main()
