"""Longest Palindromic Substring
https://leetcode.com/problems/longest-palindromic-substring/
Time: O(n^2)   Space: O(1)
"""
import sys


def solve(s):
    n = len(s)
    best_start = best_len = 0
    for center in range(2 * n - 1):
        lo = center // 2
        hi = lo + center % 2  # odd length when center is even
        while lo >= 0 and hi < n and s[lo] == s[hi]:
            lo -= 1
            hi += 1
        length = hi - lo - 1
        if length > best_len:
            best_len = length
            best_start = lo + 1
    return s[best_start:best_start + best_len]


def main():
    a0 = sys.stdin.readline().rstrip("\r\n")
    ans = solve(a0)
    print(ans)


if __name__ == "__main__":
    main()
