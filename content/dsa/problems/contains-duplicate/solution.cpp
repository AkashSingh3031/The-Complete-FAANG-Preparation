// Contains Duplicate
// https://leetcode.com/problems/contains-duplicate/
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

// ---- solution ----
bool solve(vector<int> &nums) {
    unordered_set<int> seen;
    for (int x : nums)
        if (!seen.insert(x).second) return true;
    return false;
}

int main() {
    auto a0 = readInts();
    auto ans = solve(a0);
    cout << (ans ? "true" : "false") << "\n";
    return 0;
}
