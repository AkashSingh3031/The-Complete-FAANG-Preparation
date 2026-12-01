"""Invert Binary Tree
https://leetcode.com/problems/invert-binary-tree/
Time: O(n)   Space: O(h)
"""
import sys
from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def read_tree():
    """Build a tree from a level-order line such as '3 9 20 null null 15 7'."""
    tokens = sys.stdin.readline().split()
    if not tokens or tokens[0] == "null":
        return None
    root = TreeNode(int(tokens[0]))
    queue = deque([root])
    i = 1
    while queue and i < len(tokens):
        cur = queue.popleft()
        if i < len(tokens) and tokens[i] != "null":
            cur.left = TreeNode(int(tokens[i]))
            queue.append(cur.left)
        i += 1
        if i < len(tokens) and tokens[i] != "null":
            cur.right = TreeNode(int(tokens[i]))
            queue.append(cur.right)
        i += 1
    return root


def invert(node):
    if node is None:
        return
    node.left, node.right = node.right, node.left
    invert(node.left)
    invert(node.right)


def preorder(node, out):
    if node is None:
        return
    out.append(node.val)
    preorder(node.left, out)
    preorder(node.right, out)


def solve(root):
    invert(root)
    out = []
    preorder(root, out)  # traversal only so the result can be printed and tested
    return out


def main():
    a0 = read_tree()
    ans = solve(a0)
    print(" ".join(map(str, ans)))


if __name__ == "__main__":
    main()
