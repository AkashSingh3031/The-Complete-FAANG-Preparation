#include <vector>

using namespace std;

// Class declaration normally supplied by the online judge.
class Solution {
  public:
    vector<vector<int>> solve(int A);
};

vector<vector<int>> Solution::solve(int A) {
    vector<vector<int>> mat(A);
    for(int i=0; i<A; i++) {
        mat[i].resize(i+1);
        mat[i][0]= 1, mat[i][i] = 1;
            
        for(int j=1; j<i; j++)
            mat[i][j] = mat[i-1][j-1] + mat[i-1][j];
    }
    return mat;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
