#include <vector>
using namespace std;

long util(int* denominations,int n,int value,vector<vector<long>>& dp)
{ 
    if(n==0)
    {
        return (value%denominations[0]==0);
    }
    if(dp[n][value]!=-1)
    {
        return dp[n][value];
    }  
    long nontake = util(denominations,n-1,value,dp);
    long take = 0;

    if(denominations[n]<=value)
    {
        take = util(denominations,n,value-denominations[n],dp);
    }
    return dp[n][value] = nontake+take; 
}

long countWaysToMakeChange(int *denominations, int n, int value)
{
    //Write your code here
    vector<vector<long>> dp(n,vector<long> (value+1,-1));  
    return util(denominations,n-1,value,dp);
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
