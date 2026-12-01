// LeetCode 94 - Binary Tree Inorder Traversal (Morris traversal)
// https://leetcode.com/problems/binary-tree-inorder-traversal/
//
// Morris traversal visits the nodes in order with O(1) extra space and no stack.
// For a node with a left child, find its inorder predecessor (the rightmost node of the
// left subtree) and temporarily point that predecessor's right pointer back at the node
// (a "thread"). The first time we arrive we create the thread and go left; the second
// time we arrive via the thread, so we remove it, visit the node and go right.
// Every edge is walked at most 3 times: time O(n). The tree is restored before returning.
#include <cassert>
#include <vector>

using namespace std;

struct TreeNode {
    int val;
    TreeNode *left;
    TreeNode *right;
    TreeNode() : val(0), left(nullptr), right(nullptr) {}
    TreeNode(int x) : val(x), left(nullptr), right(nullptr) {}
    TreeNode(int x, TreeNode *left, TreeNode *right) : val(x), left(left), right(right) {}
};

class Solution {
public:
    vector<int> inorderTraversal(TreeNode* root) {
        vector<int> out;
        TreeNode *cur = root;
        while (cur) {
            if (!cur->left) {
                out.push_back(cur->val);
                cur = cur->right;
                continue;
            }
            TreeNode *pred = cur->left;
            while (pred->right && pred->right != cur) pred = pred->right;
            if (!pred->right) {      // first visit: create the thread, go left
                pred->right = cur;
                cur = cur->left;
            } else {                 // second visit: remove the thread, visit, go right
                pred->right = nullptr;
                out.push_back(cur->val);
                cur = cur->right;
            }
        }
        return out;
    }
};

int main() {
    Solution s;
    assert(s.inorderTraversal(nullptr).empty());

    TreeNode single(7);
    assert(s.inorderTraversal(&single) == vector<int>({7}));

    // LeetCode example: [1, null, 2, 3] -> 1 3 2
    TreeNode n3(3), n2(2, &n3, nullptr), n1(1, nullptr, &n2);
    assert(s.inorderTraversal(&n1) == vector<int>({1, 3, 2}));

    // Perfect tree: 4 -> (2 -> (1, 3), 6 -> (5, 7))
    TreeNode a1(1), a3(3), a5(5), a7(7), a2(2, &a1, &a3), a6(6, &a5, &a7), a4(4, &a2, &a6);
    vector<int> expected = {1, 2, 3, 4, 5, 6, 7};
    assert(s.inorderTraversal(&a4) == expected);
    assert(s.inorderTraversal(&a4) == expected);  // tree was restored: same result again
    assert(a3.right == nullptr && a1.right == nullptr && a5.right == nullptr);

    // left-skewed chain 3 -> 2 -> 1
    TreeNode c1(1), c2(2, &c1, nullptr), c3(3, &c2, nullptr);
    assert(s.inorderTraversal(&c3) == vector<int>({1, 2, 3}));
    return 0;
}
