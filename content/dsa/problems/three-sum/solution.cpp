// 3Sum
// https://leetcode.com/problems/3sum/
// Time: O(n^2)   Space: O(1) extra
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
vector<vector<int>> solve(vector<int> &nums) {
    sort(nums.begin(), nums.end());
    vector<vector<int>> ans;
    int n = nums.size();
    for (int i = 0; i + 2 < n && nums[i] <= 0; i++) {
        if (i > 0 && nums[i] == nums[i - 1]) continue;  // skip duplicate first element
        int lo = i + 1, hi = n - 1;
        while (lo < hi) {
            long long sum = (long long)nums[i] + nums[lo] + nums[hi];
            if (sum < 0) lo++;
            else if (sum > 0) hi--;
            else {
                ans.push_back({nums[i], nums[lo], nums[hi]});
                lo++;
                hi--;
                while (lo < hi && nums[lo] == nums[lo - 1]) lo++;
                while (lo < hi && nums[hi] == nums[hi + 1]) hi--;
            }
        }
    }
    return ans;
}

int main() {
    auto a0 = readInts();
    auto ans = solve(a0);
    for (auto &row : ans) {
        for (size_t i = 0; i < row.size(); i++) cout << (i ? " " : "") << row[i];
        cout << "\n";
    }
    return 0;
}
