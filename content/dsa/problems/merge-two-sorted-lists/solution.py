"""Merge Two Sorted Lists
https://leetcode.com/problems/merge-two-sorted-lists/
Time: O(n + m)   Space: O(1)
"""
import sys


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def read_list():
    dummy = tail = ListNode()
    for x in map(int, sys.stdin.readline().split()):
        tail.next = ListNode(x)
        tail = tail.next
    return dummy.next


def solve(a, b):
    dummy = tail = ListNode()
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next


def main():
    a0 = read_list()
    a1 = read_list()
    ans = solve(a0, a1)
    out = []
    while ans:
        out.append(str(ans.val))
        ans = ans.next
    print(" ".join(out))


if __name__ == "__main__":
    main()
