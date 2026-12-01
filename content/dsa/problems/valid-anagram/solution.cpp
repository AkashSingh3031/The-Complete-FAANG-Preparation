// Valid Anagram
// https://leetcode.com/problems/valid-anagram/
// Time: O(n)   Space: O(1)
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

// ---- solution ----
bool solve(const string &s, const string &t) {
    if (s.size() != t.size()) return false;
    int count[26] = {0};
    for (size_t i = 0; i < s.size(); i++) {
        count[s[i] - 'a']++;
        count[t[i] - 'a']--;
    }
    for (int c : count)
        if (c != 0) return false;
    return true;
}

int main() {
    auto a0 = readLine();
    auto a1 = readLine();
    auto ans = solve(a0, a1);
    cout << (ans ? "true" : "false") << "\n";
    return 0;
}
