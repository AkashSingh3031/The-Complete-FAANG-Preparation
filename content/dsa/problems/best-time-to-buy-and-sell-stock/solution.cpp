// Best Time to Buy and Sell Stock
// https://leetcode.com/problems/best-time-to-buy-and-sell-stock/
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

static vector<int> readInts() {
    istringstream in(readLine());
    vector<int> v;
    int x;
    while (in >> x) v.push_back(x);
    return v;
}

// ---- solution ----
int solve(vector<int> &prices) {
    int best = 0, lowest = INT_MAX;
    for (int p : prices) {
        lowest = min(lowest, p);
        best = max(best, p - lowest);
    }
    return best;
}

int main() {
    auto a0 = readInts();
    auto ans = solve(a0);
    cout << ans << "\n";
    return 0;
}
