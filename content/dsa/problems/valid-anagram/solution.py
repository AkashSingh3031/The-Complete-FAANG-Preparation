"""Valid Anagram
https://leetcode.com/problems/valid-anagram/
Time: O(n)   Space: O(1)
"""
import sys


def solve(s, t):
    if len(s) != len(t):
        return False
    count = [0] * 26
    for a, b in zip(s, t):
        count[ord(a) - 97] += 1
        count[ord(b) - 97] -= 1
    return not any(count)


def main():
    a0 = sys.stdin.readline().rstrip("\r\n")
    a1 = sys.stdin.readline().rstrip("\r\n")
    ans = solve(a0, a1)
    print("true" if ans else "false")


if __name__ == "__main__":
    main()
