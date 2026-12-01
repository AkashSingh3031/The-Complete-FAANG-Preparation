// Longest Palindromic Substring
// https://leetcode.com/problems/longest-palindromic-substring/
// Time: O(n^2)   Space: O(1)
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
string solve(const string &s) {
    int n = s.size(), bestStart = 0, bestLen = 0;
    for (int center = 0; center < 2 * n - 1; center++) {
        int lo = center / 2, hi = lo + center % 2;  // odd length when center is even
        while (lo >= 0 && hi < n && s[lo] == s[hi]) {
            lo--;
            hi++;
        }
        int len = hi - lo - 1;
        if (len > bestLen) {
            bestLen = len;
            bestStart = lo + 1;
        }
    }
    return s.substr(bestStart, bestLen);
}

int main() {
    auto a0 = readLine();
    auto ans = solve(a0);
    cout << ans << "\n";
    return 0;
}
