// Word Break
// https://leetcode.com/problems/word-break/
// Time: O(n^2) substring checks   Space: O(n + dictionary)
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
bool solve(const string &s, vector<string> &words) {
    unordered_set<string> dict(words.begin(), words.end());
    size_t longest = 0;
    for (const string &w : words) longest = max(longest, w.size());
    int n = s.size();
    vector<bool> dp(n + 1, false);  // dp[i]: first i characters can be segmented
    dp[0] = true;
    for (int i = 1; i <= n; i++)
        for (int j = i - 1; j >= 0 && (size_t)(i - j) <= longest; j--)
            if (dp[j] && dict.count(s.substr(j, i - j))) {
                dp[i] = true;
                break;
            }
    return dp[n];
}

int main() {
    auto a0 = readLine();
    auto a1 = readStrs();
    auto ans = solve(a0, a1);
    cout << (ans ? "true" : "false") << "\n";
    return 0;
}
