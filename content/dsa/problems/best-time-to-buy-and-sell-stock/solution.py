"""Best Time to Buy and Sell Stock
https://leetcode.com/problems/best-time-to-buy-and-sell-stock/
Time: O(n)   Space: O(1)
"""
import sys


def solve(prices):
    best, lowest = 0, float("inf")
    for p in prices:
        lowest = min(lowest, p)
        best = max(best, p - lowest)
    return best


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    ans = solve(a0)
    print(ans)


if __name__ == "__main__":
    main()
