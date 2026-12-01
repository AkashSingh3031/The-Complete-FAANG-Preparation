"""Word Break
https://leetcode.com/problems/word-break/
Time: O(n^2) substring checks   Space: O(n + dictionary)
"""
import sys


def solve(s, words):
    dictionary = set(words)
    longest = max(map(len, words), default=0)
    n = len(s)
    dp = [True] + [False] * n  # dp[i]: first i characters can be segmented
    for i in range(1, n + 1):
        for j in range(i - 1, max(i - longest, 0) - 1, -1):
            if dp[j] and s[j:i] in dictionary:
                dp[i] = True
                break
    return dp[n]


def main():
    a0 = sys.stdin.readline().rstrip("\r\n")
    a1 = sys.stdin.readline().split()
    ans = solve(a0, a1)
    print("true" if ans else "false")


if __name__ == "__main__":
    main()
