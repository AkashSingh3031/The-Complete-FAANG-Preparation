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
class Solution
{
  public:
    TreeNode* sortedArrayToBST(vector<int>& nums)
    {
        return helper(nums, 0, nums.size()-1);
    }
    
    TreeNode* helper(vector<int>& nums, int low, int high)
    {
        if(low <= high)
        {
            int mid = low + (high-low)/2;
            TreeNode* root = new TreeNode(nums[mid]);
            root->left = helper(nums, low, mid-1);
            root->right = helper(nums, mid+1, high);
            return root;
        }
        return NULL;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
