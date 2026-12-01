#include <algorithm>

using namespace std;

long long maxSubarraySum(int arr[], int n)
{
    long long currSum=0, maxSum=0;
    for(int i=0; i<n; i++) {
        currSum += arr[i];
        maxSum = max(maxSum, currSum);
        if(currSum < 0)
            currSum=0;
    }
    return maxSum;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
