#include <algorithm>
#include <iterator>
#include <vector>

using namespace std;
int getMedian(vector<vector<int>> &matrix)
{
    // Write your code here.
    vector<int> ans;
    for(int i=0;i<matrix.size();i++)
    {
        for(int j=0;j<matrix[0].size();j++)
        {
            ans.push_back(matrix[i][j]);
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
