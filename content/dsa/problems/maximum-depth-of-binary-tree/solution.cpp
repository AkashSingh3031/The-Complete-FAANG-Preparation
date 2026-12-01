// Maximum Depth of Binary Tree
// https://leetcode.com/problems/maximum-depth-of-binary-tree/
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
int solve(TreeNode *root) {
    if (!root) return 0;
    return 1 + max(solve(root->left), solve(root->right));
}

int main() {
    auto a0 = readTree();
    auto ans = solve(a0);
    cout << ans << "\n";
    return 0;
}
