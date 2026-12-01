// Group Anagrams
// https://leetcode.com/problems/group-anagrams/
// Time: O(n * k log k)   Space: O(n * k)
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

// ---- solution ----
vector<vector<string>> solve(vector<string> &words) {
    unordered_map<string, vector<string>> groups;
    for (const string &w : words) {
        string key = w;
        sort(key.begin(), key.end());
        groups[key].push_back(w);
    }
    vector<vector<string>> ans;
    for (auto &kv : groups) {
        sort(kv.second.begin(), kv.second.end());
        ans.push_back(kv.second);
    }
    sort(ans.begin(), ans.end());  // canonical order for testing
    return ans;
}

int main() {
    auto a0 = readStrs();
    auto ans = solve(a0);
    for (auto &row : ans) {
        for (size_t i = 0; i < row.size(); i++) cout << (i ? " " : "") << row[i];
        cout << "\n";
    }
    return 0;
}
