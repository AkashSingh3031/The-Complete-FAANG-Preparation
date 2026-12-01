// Trapping Rain Water
// https://leetcode.com/problems/trapping-rain-water/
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
long long solve(vector<int> &height) {
    int lo = 0, hi = (int)height.size() - 1;
    int leftMax = 0, rightMax = 0;
    long long water = 0;
    while (lo < hi) {
        if (height[lo] < height[hi]) {
            leftMax = max(leftMax, height[lo]);
            water += leftMax - height[lo++];
        } else {
            rightMax = max(rightMax, height[hi]);
            water += rightMax - height[hi--];
        }
    }
    return water;
}

int main() {
    auto a0 = readInts();
    auto ans = solve(a0);
    cout << ans << "\n";
    return 0;
}
