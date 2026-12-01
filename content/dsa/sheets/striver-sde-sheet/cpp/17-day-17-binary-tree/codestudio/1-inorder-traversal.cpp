#include <stack>
#include <vector>

using namespace std;

// Node type normally supplied by the online judge.
struct TreeNode {
    int data;
    TreeNode *left;
    TreeNode *right;
    TreeNode() : data(), left(nullptr), right(nullptr) {}
    TreeNode(int x) : data(x), left(nullptr), right(nullptr) {}
    TreeNode(int x, TreeNode *a, TreeNode *b) : data(x), left(a), right(b) {}
};

/*
    Following is Binary Tree Node structure:
    class TreeNode
    {
    public:
        int data;
        TreeNode *left, *right;
        TreeNode() : data(0), left(NULL), right(NULL) {}
        TreeNode(int x) : data(x), left(NULL), right(NULL) {}
        TreeNode(int x, TreeNode *left, TreeNode *right) : data(x), left(left), right(right) {}
    };
*/
vector<int> getInOrderTraversal(TreeNode *root)
{
    // Write your code here.
    vector<int> vector;
    if(!root)
        return vector;
    stack<TreeNode *> stack;
    stack.push(root);
    while(!stack.empty())
    {
        TreeNode *pNode = stack.top();
        if(pNode->left)
        {
            stack.push(pNode->left);
            pNode->left = NULL;
        }
        else
        {
            vector.push_back(pNode->data);
            stack.pop();
            if(pNode->right)
                stack.push(pNode->right);
        }
    }
    return vector;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
