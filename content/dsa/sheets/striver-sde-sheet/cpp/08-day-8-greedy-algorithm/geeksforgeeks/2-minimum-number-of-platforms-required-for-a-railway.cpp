// Program to find minimum number of platforms
// required on a railway station
#include <vector>
#include <algorithm>
#include <iostream>
using namespace std;


 // } Driver Code Ends
class Solution{
    public:
    //Function to find the minimum number of platforms required at the
    //railway station such that no train waits.
    int findPlatform(int arr[], int dep[], int n)
    {
    	// Your code here
    	sort(arr,arr+n);
    	sort(dep,dep+n);
    	int j=0;
    	int ans=0;
    	
    	for(int i=0;i<n;i++)
    	{
    	    if(arr[i]<=dep[j])
    	        ans++;
    	    else
    	       j++;
    	}
    	return ans;
    }
};


// { Driver Code Starts.
// Driver code
int main()
{
    int t;
    cin>>t;
    while(t--) 
    {
        int n;
        cin>>n;
        vector<int> arr_storage(n); int *arr = arr_storage.data();
        vector<int> dep_storage(n); int *dep = dep_storage.data();
        for(int i=0;i<n;i++)
            cin>>arr[i];
        for(int j=0;j<n;j++){
            cin>>dep[j];
        }
        Solution ob;
        cout <<ob.findPlatform(arr, dep, n)<<endl;
    } 
   return 0;
}  // } Driver Code Ends