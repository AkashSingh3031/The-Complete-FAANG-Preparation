#include <algorithm>
#include <vector>

using namespace std;
int cutRod(vector<int> &price, int n)
{
    // Write your code here.
    vector<int> dp(n);
    dp[0]=price[0];
    for(int i=1;i<n;i++)
    {
        int m=price[i];
        for(int j=i-1;j>=0;j--)
        {
            m=max(price[i-j-1]+dp[j],m);
        }
        dp[i]=m;
    }
    return dp[n-1];
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
