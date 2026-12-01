/*
Following is the structure of Tree Node

class TreeNode 
{
   public:
    int val;
    TreeNode* left;
    TreeNode* right;

    TreeNode(int val) 
    {
        this->val = val;
        left = NULL;
        right = NULL;
    }
};
*/
#include <stack>
#include <vector>

using namespace std;

// Node type normally supplied by the online judge.
struct TreeNode {
    int val;
    TreeNode *left;
    TreeNode *right;
    TreeNode() : val(), left(nullptr), right(nullptr) {}
    TreeNode(int x) : val(x), left(nullptr), right(nullptr) {}
    TreeNode(int x, TreeNode *a, TreeNode *b) : val(x), left(a), right(b) {}
};
vector<int> postorderTraversal(TreeNode* root)
{
    // Write your code here	
    vector<int> nodes;
    stack<TreeNode*> todo;
    TreeNode* last = NULL;
    while (root || !todo.empty()) {
        if (root) {
            todo.push(root);
            root = root -> left;
        } else {
            TreeNode* node = todo.top();
            if (node -> right && last != node -> right) {
                root = node -> right;
            } else {
                nodes.push_back(node -> val);
                last = node;
                todo.pop();
            }
        }
    }
    return nodes;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
