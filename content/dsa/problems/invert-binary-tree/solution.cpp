// Invert Binary Tree
// https://leetcode.com/problems/invert-binary-tree/
// Time: O(n)   Space: O(h)
#include <algorithm>
#include <climits>
#include <cstdio>
#include <functional>
#include <iostream>
#include <numeric>
#include <queue>
#include <sstream>
#include <stack>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>
using namespace std;

// ---- input helpers (driver only) ----
static string readLine() {
    string line;
    getline(cin, line);
    if (!line.empty() && line.back() == '\r') line.pop_back();
    return line;
}

static vector<string> readStrs() {
    istringstream in(readLine());
    vector<string> v;
    string w;
    while (in >> w) v.push_back(w);
    return v;
}

struct TreeNode {
    int val;
    TreeNode *left = nullptr, *right = nullptr;
    explicit TreeNode(int v) : val(v) {}
};

// Builds a tree from a level-order line such as "3 9 20 null null 15 7".
static TreeNode *readTree() {
    vector<string> t = readStrs();
    if (t.empty() || t[0] == "null") return nullptr;
    TreeNode *root = new TreeNode(stoi(t[0]));
    queue<TreeNode *> q;
    q.push(root);
    size_t i = 1;
    while (!q.empty() && i < t.size()) {
        TreeNode *cur = q.front();
        q.pop();
        if (i < t.size() && t[i] != "null") q.push(cur->left = new TreeNode(stoi(t[i])));
        i++;
        if (i < t.size() && t[i] != "null") q.push(cur->right = new TreeNode(stoi(t[i])));
        i++;
    }
    return root;
}

// ---- solution ----
static void invert(TreeNode *node) {
    if (!node) return;
    swap(node->left, node->right);
    invert(node->left);
    invert(node->right);
}

static void preorder(TreeNode *node, vector<int> &out) {
    if (!node) return;
    out.push_back(node->val);
    preorder(node->left, out);
    preorder(node->right, out);
}

vector<int> solve(TreeNode *root) {
    invert(root);
    vector<int> out;
    preorder(root, out);  // traversal only so the result can be printed and tested
    return out;
}

int main() {
    auto a0 = readTree();
    auto ans = solve(a0);
    for (size_t i = 0; i < ans.size(); i++) cout << (i ? " " : "") << ans[i];
    cout << "\n";
    return 0;
}
