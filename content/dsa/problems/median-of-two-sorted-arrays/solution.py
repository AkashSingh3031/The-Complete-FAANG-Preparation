"""Median of Two Sorted Arrays
https://leetcode.com/problems/median-of-two-sorted-arrays/
Time: O(log(min(m, n)))   Space: O(1)
"""
import sys


def solve(a, b):
    if len(a) > len(b):
        a, b = b, a  # binary search on the shorter array
    m, n = len(a), len(b)
    half = (m + n + 1) // 2
    lo, hi = 0, m
    inf = float("inf")
    while lo <= hi:
        i = lo + (hi - lo) // 2  # take i from a and j from b
        j = half - i
        a_left = a[i - 1] if i > 0 else -inf
        a_right = a[i] if i < m else inf
        b_left = b[j - 1] if j > 0 else -inf
        b_right = b[j] if j < n else inf
        if a_left > b_right:
            hi = i - 1
        elif b_left > a_right:
            lo = i + 1
        else:
            left_max = max(a_left, b_left)
            if (m + n) % 2 == 1:
                return float(left_max)
            return (left_max + min(a_right, b_right)) / 2.0
    return 0.0  # unreachable for valid (sorted, not both empty) input


def main():
    a0 = list(map(int, sys.stdin.readline().split()))
    a1 = list(map(int, sys.stdin.readline().split()))
    ans = solve(a0, a1)
    print(f"{ans:.1f}")


if __name__ == "__main__":
    main()
