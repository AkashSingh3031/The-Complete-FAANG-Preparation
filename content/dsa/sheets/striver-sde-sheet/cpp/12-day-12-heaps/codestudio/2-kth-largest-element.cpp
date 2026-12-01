#include <algorithm>
#include <iterator>
#include <vector>

using namespace std;
vector<int> kthSmallLarge(vector<int> &arr, int n, int k)
{
	// Write your code here.
    sort(arr.begin(),arr.end());
    vector<int> res;
    res.push_back(arr[k-1]);
    res.push_back(arr[n-k]);
    return res;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
