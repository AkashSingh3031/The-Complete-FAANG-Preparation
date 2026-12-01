"""Maximum Depth of Binary Tree
https://leetcode.com/problems/maximum-depth-of-binary-tree/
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


def solve(root):
    if root is None:
        return 0
    return 1 + max(solve(root.left), solve(root.right))


def main():
    a0 = read_tree()
    ans = solve(a0)
    print(ans)


if __name__ == "__main__":
    main()
