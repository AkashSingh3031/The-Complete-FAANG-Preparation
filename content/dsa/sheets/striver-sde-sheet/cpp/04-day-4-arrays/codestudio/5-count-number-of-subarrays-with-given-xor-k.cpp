#include <algorithm>
#include <iterator>
#include <map>
#include <vector>

using namespace std;
int subarraysXor(vector<int> &arr, int x)
{
    // Write your code here.
    map<int,int> mp;
    int xr =0 , count = 0;
    for(int i=0;i<arr.size();i++) {
        xr ^=arr[i];
        if(xr == x) 
            count++;
        if(mp.find(xr ^ x) != mp.end())
            count += mp[xr ^ x];
        mp[xr]++;
    }
    return count;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
