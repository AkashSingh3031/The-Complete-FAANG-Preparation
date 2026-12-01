#include <algorithm>
#include <iterator>
#include <string>
#include <vector>

using namespace std;

// Class declaration normally supplied by the online judge.
class Solution {
  public:
    int solve(string A);
};

int Solution::solve(string A) {
    string input = A + "@";
    reverse(A.begin(),A.end());
    input += A;
    int n = input.size();
    vector<int>lps(n);
    lps[0] = 0;
    for(int i = 1 ; i < n ; ++i){
        int x = lps[i-1];
        while(input[x] != input[i]){
            if(x == 0){
                x = -1;
                break;
            }
            x = lps[x-1];
        }
        lps[i] = x + 1;
    }
    return A.size() - lps[n-1];
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
