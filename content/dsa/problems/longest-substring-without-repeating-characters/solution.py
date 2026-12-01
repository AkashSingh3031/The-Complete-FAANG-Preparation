"""Longest Substring Without Repeating Characters
https://leetcode.com/problems/longest-substring-without-repeating-characters/
Time: O(n)   Space: O(min(n, alphabet))
"""
import sys


def solve(s):
    last = {}  # character -> last index seen
    best = left = 0
    for right, ch in enumerate(s):
        if ch in last:
            left = max(left, last[ch] + 1)
        last[ch] = right
        best = max(best, right - left + 1)
    return best


def main():
    a0 = sys.stdin.readline().rstrip("\r\n")
    ans = solve(a0)
    print(ans)


if __name__ == "__main__":
    main()
