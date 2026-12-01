"""Group Anagrams
https://leetcode.com/problems/group-anagrams/
Time: O(n * k log k)   Space: O(n * k)
"""
import sys


def solve(words):
    groups = {}
    for w in words:
        groups.setdefault("".join(sorted(w)), []).append(w)
    return sorted(sorted(g) for g in groups.values())  # canonical order for testing


def main():
    a0 = sys.stdin.readline().split()
    ans = solve(a0)
    for row in ans:
        print(" ".join(row))


if __name__ == "__main__":
    main()
