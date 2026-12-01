// Median of Two Sorted Arrays
// https://leetcode.com/problems/median-of-two-sorted-arrays/
// Time: O(log(min(m, n)))   Space: O(1)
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
double solve(vector<int> &a, vector<int> &b) {
    if (a.size() > b.size()) return solve(b, a);  // binary search on the shorter array
    int m = a.size(), n = b.size(), half = (m + n + 1) / 2;
    int lo = 0, hi = m;
    while (lo <= hi) {
        int i = lo + (hi - lo) / 2, j = half - i;  // take i from a and j from b
        long long aLeft = i > 0 ? a[i - 1] : LLONG_MIN, aRight = i < m ? a[i] : LLONG_MAX;
        long long bLeft = j > 0 ? b[j - 1] : LLONG_MIN, bRight = j < n ? b[j] : LLONG_MAX;
        if (aLeft > bRight) hi = i - 1;
        else if (bLeft > aRight) lo = i + 1;
        else {
            long long leftMax = max(aLeft, bLeft);
            if ((m + n) % 2 == 1) return (double)leftMax;
            return (leftMax + min(aRight, bRight)) / 2.0;
        }
    }
    return 0.0;  // unreachable for valid (sorted, not both empty) input
}

int main() {
    auto a0 = readInts();
    auto a1 = readInts();
    auto ans = solve(a0, a1);
    printf("%.1f\n", ans);
    return 0;
}
