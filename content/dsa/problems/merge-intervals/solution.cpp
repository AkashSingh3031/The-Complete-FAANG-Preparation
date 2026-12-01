// Merge Intervals
// https://leetcode.com/problems/merge-intervals/
// Time: O(n log n)   Space: O(n)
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

static vector<vector<int>> readMatrix() {
    int n = stoi(readLine());
    vector<vector<int>> m(n);
    for (auto &row : m) {
        istringstream in(readLine());
        int x;
        while (in >> x) row.push_back(x);
    }
    return m;
}

// ---- solution ----
vector<vector<int>> solve(vector<vector<int>> &intervals) {
    sort(intervals.begin(), intervals.end());
    vector<vector<int>> merged;
    for (auto &cur : intervals) {
        if (!merged.empty() && cur[0] <= merged.back()[1])
            merged.back()[1] = max(merged.back()[1], cur[1]);  // overlaps: extend
        else
            merged.push_back(cur);
    }
    return merged;
}

int main() {
    auto a0 = readMatrix();
    auto ans = solve(a0);
    for (auto &row : ans) {
        for (size_t i = 0; i < row.size(); i++) cout << (i ? " " : "") << row[i];
        cout << "\n";
    }
    return 0;
}
