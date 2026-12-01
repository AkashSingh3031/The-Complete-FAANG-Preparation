// Climbing Stairs
// https://leetcode.com/problems/climbing-stairs/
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

static int readInt() { return stoi(readLine()); }

// ---- solution ----
long long solve(int n) {
    long long prev = 1, cur = 1;  // ways(0), ways(1)
    for (int i = 2; i <= n; i++) {
        long long next = prev + cur;
        prev = cur;
        cur = next;
    }
    return cur;
}

int main() {
    auto a0 = readInt();
    auto ans = solve(a0);
    cout << ans << "\n";
    return 0;
}
