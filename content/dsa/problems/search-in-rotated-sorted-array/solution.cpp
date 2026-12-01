// Search in Rotated Sorted Array
// https://leetcode.com/problems/search-in-rotated-sorted-array/
// Time: O(log n)   Space: O(1)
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
int solve(vector<int> &nums, int target) {
    int lo = 0, hi = (int)nums.size() - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] == target) return mid;
        if (nums[lo] <= nums[mid]) {  // left half is sorted
            if (nums[lo] <= target && target < nums[mid]) hi = mid - 1;
            else lo = mid + 1;
        } else {  // right half is sorted
            if (nums[mid] < target && target <= nums[hi]) lo = mid + 1;
            else hi = mid - 1;
        }
    }
    return -1;
}

int main() {
    auto a0 = readInts();
    auto a1 = readInt();
    auto ans = solve(a0, a1);
    cout << ans << "\n";
    return 0;
}
