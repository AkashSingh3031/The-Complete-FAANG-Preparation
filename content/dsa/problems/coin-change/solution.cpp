// Coin Change
// https://leetcode.com/problems/coin-change/
// Time: O(amount * coins)   Space: O(amount)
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
int solve(vector<int> &coins, int amount) {
    const int INF = amount + 1;  // larger than any real answer
    vector<int> dp(amount + 1, INF);
    dp[0] = 0;
    for (int a = 1; a <= amount; a++)
        for (int c : coins)
            if (c <= a) dp[a] = min(dp[a], dp[a - c] + 1);
    return dp[amount] == INF ? -1 : dp[amount];
}

int main() {
    auto a0 = readInts();
    auto a1 = readInt();
    auto ans = solve(a0, a1);
    cout << ans << "\n";
    return 0;
}
