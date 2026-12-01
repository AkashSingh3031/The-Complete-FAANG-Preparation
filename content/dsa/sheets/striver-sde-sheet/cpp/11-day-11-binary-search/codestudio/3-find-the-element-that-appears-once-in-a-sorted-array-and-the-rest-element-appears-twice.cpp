#include <vector>

using namespace std;

int uniqueElement(vector<int> arr, int n)
{
	// Write your code here
    int xr{};
    for(auto num: arr)
        xr = xr^num;
    return xr;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
