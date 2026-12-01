#include <algorithm>
#include <iterator>
#include <map>
#include <vector>

using namespace std;

// Class declaration normally supplied by the online judge.
class Solution {
  public:
    int solve(vector<int> &A, int B);
};

int Solution::solve(vector<int> &A, int B) {
    map<int,int> mp;
    int xr =0 , count = 0;
    for(int i=0;i<A.size();i++) {
        xr ^=A[i];
        if(xr == B) 
            count++;
        if(mp.find(xr ^ B) != mp.end())
            count += mp[xr ^ B];
        mp[xr]++;
    }
    return count;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
