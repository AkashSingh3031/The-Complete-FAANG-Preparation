#include <iterator>
#include <map>
#include <set>
#include <vector>

using namespace std;

// Node type normally supplied by the online judge.
struct TreeNode {
    int val;
    TreeNode *left;
    TreeNode *right;
    TreeNode *back;
    TreeNode() : val(), left(nullptr), right(nullptr), back(nullptr) {}
    TreeNode(int x) : val(x), left(nullptr), right(nullptr), back(nullptr) {}
    TreeNode(int x, TreeNode *a, TreeNode *b) : val(x), left(a), right(b), back(nullptr) {}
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
    map<int, map<int, multiset<int>>> m;
    void dfs(TreeNode* r, int x, int y) {
        if (r != nullptr) {
            m[x][y].insert(r->val);
            dfs(r->left, x - 1, y + 1);
            dfs(r->right, x + 1, y + 1);
        }
    }
    
    vector<vector<int>> verticalTraversal(TreeNode* r, vector<vector<int>> res = {}) {
        dfs(r, 0, 0);
        for (auto itx = m.begin(); itx != m.end(); ++itx) {
            res.push_back(vector<int>());
            for (auto ity = itx->second.begin(); ity != itx->second.end(); ++ity) {
                res.back().insert(end(res.back()), begin(ity->second), end(ity->second));
            }
        }
        return res;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
