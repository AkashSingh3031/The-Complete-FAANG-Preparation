#include <vector>
#include <algorithm>
#include <iterator>
#include <queue>
#include <utility>

using namespace std;

// Node type normally supplied by the online judge.
struct TreeNode {
    int val;
    int size;
    TreeNode *left;
    TreeNode *right;
    TreeNode *back;
    TreeNode() : val(), size(0), left(nullptr), right(nullptr), back(nullptr) {}
    TreeNode(int x) : val(x), size(0), left(nullptr), right(nullptr), back(nullptr) {}
    TreeNode(int x, TreeNode *a, TreeNode *b) : val(x), size(0), left(a), right(b), back(nullptr) {}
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
    int widthOfBinaryTree(TreeNode* root) {
        if(root == NULL)
            return 0;
        
        int res = 1;
        queue<pair<TreeNode*, int>> q;
        
        q.push({root, 0});
        
        while(!q.empty())
        {
            int cnt = q.size();
            int start = q.front().second;
            int end = q.back().second;
            
            res = max(res,end-start + 1);
            
            for(int i = 0; i <cnt; ++i)
            {
                pair<TreeNode*, int> p = q.front();
                int idx = p.second - start;
                
                q.pop();
                
                if(p.first->left != NULL)
                    q.push({p.first->left, (long long)2 * idx + 1});
                
                if(p.first->right != NULL)
                    q.push({p.first->right, (long long) 2 * idx + 2});
            }
        }
        
        return res;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
