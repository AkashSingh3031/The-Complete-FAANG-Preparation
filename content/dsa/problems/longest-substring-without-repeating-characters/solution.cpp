// Longest Substring Without Repeating Characters
// https://leetcode.com/problems/longest-substring-without-repeating-characters/
// Time: O(n)   Space: O(min(n, alphabet))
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
int solve(const string &s) {
    unordered_map<char, int> last;  // character -> last index seen
    int best = 0, left = 0;
    for (int right = 0; right < (int)s.size(); right++) {
        auto it = last.find(s[right]);
        if (it != last.end()) left = max(left, it->second + 1);
        last[s[right]] = right;
        best = max(best, right - left + 1);
    }
    return best;
}

int main() {
    auto a0 = readLine();
    auto ans = solve(a0);
    cout << ans << "\n";
    return 0;
}
