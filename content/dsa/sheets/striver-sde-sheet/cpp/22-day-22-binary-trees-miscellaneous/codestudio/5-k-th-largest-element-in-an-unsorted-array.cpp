#include <algorithm>
#include <iterator>
#include <vector>

using namespace std;
int kthLargest(vector<int>& arr, int size, int K)
{
	// Write your code here.
    sort(arr.begin(),arr.end());
    return arr[size-K];
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
