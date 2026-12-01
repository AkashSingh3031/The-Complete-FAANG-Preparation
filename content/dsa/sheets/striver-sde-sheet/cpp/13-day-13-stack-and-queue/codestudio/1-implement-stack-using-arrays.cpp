#include <algorithm>
#include <iterator>
#include <vector>

using namespace std;
vector<int> maxXorQueries(vector<int> &arr, vector<vector<int>> &queries){
    
    sort(arr.begin(),arr.end());
    vector<int> v;
    
    for(int i =0;i<queries.size();i++){
        int xo = queries[i][0];
        int limit = queries[i][1];
        int maxi =-1;
        for(int j =0;j<arr.size();j++){
            if(arr[j]>limit){
                break;
            }else{
                int res = xo^arr[j];
                maxi=max(maxi,res);
            }
            
        }
        v.push_back(maxi);
    }
    return v;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
