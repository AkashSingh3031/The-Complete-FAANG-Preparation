#include <vector>

using namespace std;
vector<vector<long long int>> printPascal(int n) 
{
    // Write your code here.
    vector<vector<long long int>> mat(n);
    
    for(int i=0; i<n; i++) {
        mat[i].resize(i+1);
        mat[i][0] = 1, mat[i][i] = 1;
        
        for(int j=1; j<i; j++)
            mat[i][j] = mat[i-1][j-1] + mat[i-1][j];
    }
    return mat;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
