"""Coin Change
https://leetcode.com/problems/coin-change/
Time: O(amount * coins)   Space: O(amount)
"""
import sys


def solve(coins, amount):
    inf = amount + 1  # larger than any real answer
    dp = [0] + [inf] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1
    return -1 if dp[amount] == inf else dp[amount]


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    a1 = int(sys.stdin.readline())
    ans = solve(a0, a1)
    print(ans)


if __name__ == "__main__":
    main()
