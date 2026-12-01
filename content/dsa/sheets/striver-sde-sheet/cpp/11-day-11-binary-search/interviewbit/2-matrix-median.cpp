#include <algorithm>
#include <iterator>
#include <vector>

using namespace std;

// Class declaration normally supplied by the online judge.
class Solution {
  public:
    int findMedian(vector<vector<int> > &A);
};

int Solution::findMedian(vector<vector<int> > &A) {
    vector<int> ans;
    for(int i=0;i<A.size();i++)
    {
        for(int j=0;j<A[0].size();j++)
        {
            ans.push_back(A[i][j]);
        }
    }
    
    sort(ans.begin(), ans.end());
    int m=ans.size()/2;
    int x=ans[m];
    return x;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
