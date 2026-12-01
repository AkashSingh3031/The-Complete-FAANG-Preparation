#include <vector>

using namespace std;

// Node type normally supplied by the online judge.
struct TreeNode {
    int val;
    int size;
    TreeNode *left;
    TreeNode *right;
    TreeNode() : val(), size(0), left(nullptr), right(nullptr) {}
    TreeNode(int x) : val(x), size(0), left(nullptr), right(nullptr) {}
    TreeNode(int x, TreeNode *a, TreeNode *b) : val(x), size(0), left(a), right(b) {}
};

/**
 * Definition for a binary tree node.
 * struct TreeNode {
 *     int val;
 *     TreeNode *left;
 *     TreeNode *right;
 *     TreeNode() : val(0), left(nullptr), right(nullptr) {}
 *     TreeNode(int x) : val(x), left(nullptr), right(nullptr) {}
 *     TreeNode(int x, TreeNode *left, TreeNode *right) : val(x), left(left), right(right) {}
 * };
 */
class Solution {
public:
    TreeNode* buildTree(vector<int>& preorder, vector<int>& inorder) {
        int rootIdx = 0;
        return build(preorder, inorder, rootIdx, 0, inorder.size()-1);
    }
    
    TreeNode* build(vector<int>& preorder, vector<int>& inorder, int& rootIdx, int left, int right) {
        if (left > right) 
            return NULL;
        int pivot = left; 
        while(inorder[pivot] != preorder[rootIdx]) 
            pivot++;
        
        rootIdx++;
        TreeNode* newNode = new TreeNode(inorder[pivot]);
        newNode->left = build(preorder, inorder, rootIdx, left, pivot-1);
        newNode->right = build(preorder, inorder, rootIdx, pivot+1, right);
        return newNode;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
