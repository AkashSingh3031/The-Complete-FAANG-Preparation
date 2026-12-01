"""Valid Parentheses
https://leetcode.com/problems/valid-parentheses/
Time: O(n)   Space: O(n)
"""
import sys


def solve(s):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for c in s:
        if c in pairs:
            if not stack or stack.pop() != pairs[c]:
                return False
        else:
            stack.append(c)
    return not stack


def main():
    a0 = sys.stdin.readline().rstrip("\r\n")
    ans = solve(a0)
    print("true" if ans else "false")


if __name__ == "__main__":
    main()
