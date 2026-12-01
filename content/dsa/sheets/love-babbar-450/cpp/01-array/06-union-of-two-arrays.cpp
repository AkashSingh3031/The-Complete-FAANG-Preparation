#include <vector>
#include <iostream>
#include <set>
using namespace std;

 // } Driver Code Ends
//User function template in C++

class Solution{
    public:
    //Function to return the count of number of elements in union of two arrays.
    int doUnion(int a[], int n, int b[], int m)  {
        //code here
        set<int>s;
        for (int i = 0; i < n; i++)
        s.insert(a[i]);
        for (int i = 0; i < m; i++)
        s.insert(b[i]);
        return s.size();
    }
};

// { Driver Code Starts.

int main() {
	
	int t;
	cin >> t;
	
	while(t--){
	    
	    int n, m;
	    cin >> n >> m;
	    vector<int> a(n); vector<int> b(m);
	   
	    for(int i = 0;i<n;i++)
	       cin >> a[i];
	       
	    for(int i = 0;i<m;i++)
	       cin >> b[i];
	    Solution ob;
	    cout << ob.doUnion(a.data(), n, b.data(), m) << endl;
	    
	}
	
	return 0;
}