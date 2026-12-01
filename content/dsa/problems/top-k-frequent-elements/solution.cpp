// Top K Frequent Elements
// https://leetcode.com/problems/top-k-frequent-elements/
// Time: O(n)   Space: O(n)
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

static vector<int> readInts() {
    istringstream in(readLine());
    vector<int> v;
    int x;
    while (in >> x) v.push_back(x);
    return v;
}

static int readInt() { return stoi(readLine()); }

// ---- solution ----
vector<int> solve(vector<int> &nums, int k) {
    unordered_map<int, int> count;
    for (int x : nums) count[x]++;
    vector<vector<int>> bucket(nums.size() + 1);  // bucket[c] = values that occur c times
    for (auto &kv : count) bucket[kv.second].push_back(kv.first);
    vector<int> ans;
    for (int c = nums.size(); c >= 1 && (int)ans.size() < k; c--)
        for (int v : bucket[c])
            if ((int)ans.size() < k) ans.push_back(v);
    sort(ans.begin(), ans.end());  // canonical order for testing
    return ans;
}

int main() {
    auto a0 = readInts();
    auto a1 = readInt();
    auto ans = solve(a0, a1);
    for (size_t i = 0; i < ans.size(); i++) cout << (i ? " " : "") << ans[i];
    cout << "\n";
    return 0;
}
