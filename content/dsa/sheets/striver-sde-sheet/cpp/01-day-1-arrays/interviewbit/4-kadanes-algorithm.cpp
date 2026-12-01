#include <algorithm>
#include <vector>

using namespace std;

// Class declaration normally supplied by the online judge.
class Solution {
  public:
    int maxSubArray(const vector<int> &A);
};

int Solution::maxSubArray(const vector<int> &A) {
    int curr_sum = A[0], max_sum = A[0];
    for(int i=1; i<A.size(); i++)
    {
        curr_sum = max(A[i], curr_sum+A[i]);
        if(curr_sum > max_sum)
            max_sum = curr_sum;
    }
    return max_sum;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
