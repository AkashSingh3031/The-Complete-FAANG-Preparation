// InterviewBit - Best Time to Buy and Sell Stocks I
// https://www.interviewbit.com/problems/best-time-to-buy-and-sell-stocks-i/
//
// One pass: remember the cheapest price seen so far and the best profit obtainable by
// selling today. Time O(n), space O(1). An empty array (allowed on InterviewBit) gives 0.
#include <algorithm>
#include <cassert>
#include <vector>
using namespace std;

class Solution {
  public:
    int maxProfit(const vector<int> &A);
};

int Solution::maxProfit(const vector<int> &A) {
    if (A.empty()) return 0;
    int buy = A[0], best = 0;
    for (size_t i = 1; i < A.size(); i++) {
        best = max(best, A[i] - buy);
        buy = min(buy, A[i]);
    }
    return best;
}

int main() {
    Solution s;
    assert(s.maxProfit({1, 2}) == 1);
    assert(s.maxProfit({1, 4, 5, 2, 4}) == 4);
    assert(s.maxProfit({7, 1, 5, 3, 6, 4}) == 5);
    assert(s.maxProfit({7, 6, 4, 3, 1}) == 0);
    assert(s.maxProfit({}) == 0);
    assert(s.maxProfit({5}) == 0);
    return 0;
}
