// House Robber
// https://leetcode.com/problems/house-robber/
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
long long solve(vector<int> &nums) {
    long long skipPrev = 0, takePrev = 0;  // best up to i-2, best up to i-1
    for (int x : nums) {
        long long cur = max(takePrev, skipPrev + x);
        skipPrev = takePrev;
        takePrev = cur;
    }
    return takePrev;
}

int main() {
    auto a0 = readInts();
    auto ans = solve(a0);
    cout << ans << "\n";
    return 0;
}
