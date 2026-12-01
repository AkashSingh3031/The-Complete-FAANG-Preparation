//Link: https://practice.geeksforgeeks.org/problems/stickler-theif-1587115621/1

/*
Stickler the thief wants to loot money from a society having n houses in a single line. He is a weird person and follows a certain rule when looting the houses. According to the rule, he will never loot two consecutive houses. At the same time, he wants to maximize the amount he loots. The thief knows which house has what amount of money but is unable to come up with an optimal looting strategy. He asks for your help to find the maximum money he can get if he strictly follows the rule. Each house has a[i] amount of money present in it.

Example 1:

Input:
n = 6
a[] = {5,5,10,100,10,5}
Output: 110
Explanation: 5+100+5=110*/
#include <vector>
#include <algorithm>
#include <iostream>
using namespace std;
typedef long long int ll;

 // } Driver Code Ends


class Solution
{
    public:
    //Function to find the maximum money the thief can get.
     
    int FindMaxSum(int arr[], int n)
    {
        // Your code here
        vector<int> dp(n+1);
        
        dp[0]=0;
        dp[1]=arr[0];
        dp[2]=max(arr[0],arr[1]);
        for(int i=3;i<=n;i++)
        {
            dp[i]=max(dp[i-1],dp[i-2]+arr[i-1]);
        }
        return dp[n];
    }
};

// { Driver Code Starts.
int main()
{
    //taking total testcases
	int t;
	cin>>t;
	while(t--)
	{
	    //taking number of houses
		int n;
		cin>>n;
		vector<int> a(n);
		
		//inserting money of each house in the array
		for(int i=0;i<n;++i)
			cin>>a[i];
		Solution ob;
		//calling function FindMaxSum()
		cout<<ob.FindMaxSum(a.data(),n)<<endl;
	}
	return 0;
}
  // } Driver Code Ends