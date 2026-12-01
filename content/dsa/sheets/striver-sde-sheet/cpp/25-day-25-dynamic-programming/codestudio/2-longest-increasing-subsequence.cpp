#include <algorithm>
#include <iterator>
#include <vector>

using namespace std;
int longestIncreasingSubsequence(int arr[], int n)
{
    // Write Your Code here
    vector<int> res;
    for(int i=0; i<n; i++) {
        auto it = std::lower_bound(res.begin(), res.end(), arr[i]);
        if(it==res.end()) res.push_back(arr[i]);
        else *it = arr[i];
    }
    return res.size();
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
