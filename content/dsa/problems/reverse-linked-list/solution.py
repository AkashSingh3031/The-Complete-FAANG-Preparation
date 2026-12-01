"""Reverse Linked List
https://leetcode.com/problems/reverse-linked-list/
Time: O(n)   Space: O(1)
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


def solve(head):
    prev = None
    while head:
        head.next, prev, head = prev, head, head.next
    return prev


def main():
    a0 = read_list()
    ans = solve(a0)
    out = []
    while ans:
        out.append(str(ans.val))
        ans = ans.next
    print(" ".join(out))


if __name__ == "__main__":
    main()
