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

// Class declaration normally supplied by the online judge.
class Solution {
  public:
    vector<int> solve(TreeNode* A, int B);
};

/**
 * Definition for binary tree
 * struct TreeNode {
 *     int val;
 *     TreeNode *left;
 *     TreeNode *right;
 *     TreeNode(int x) : val(x), left(NULL), right(NULL) {}
 * };
 */
vector<int>g;
void f(TreeNode* A,int B,vector<int>v)
{
    if(A==0)
        return ;
    v.push_back(A->val);
    if(B==A->val)
    {
        g=v;
        return ;
    }
    f(A->left,B,v);
    f(A->right,B,v);
}
vector<int> Solution::solve(TreeNode* A, int B) {
    vector<int>ans;
    f(A,B,ans);
    return g;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
