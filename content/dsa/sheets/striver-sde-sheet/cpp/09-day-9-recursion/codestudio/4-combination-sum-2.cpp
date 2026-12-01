#include <algorithm>
#include <iterator>
#include <vector>

using namespace std;

void func(int index,int target,vector<int>&arr,int n,vector<int>&temp,vector<vector<int>>&ans){
    if(target==0){
        ans.push_back(temp);
        return ;
    }
    for(int i=index;i<n;i++){
        if(i>index && arr[i]==arr[i-1]){
            continue;
        }
        if(arr[i]>target){
            break;
        }
        temp.push_back(arr[i]);
        func(i+1,target-arr[i],arr,n,temp,ans);
        temp.pop_back();
    }
}

vector<vector<int>> combinationSum2(vector<int> &arr, int n, int target)
{
    sort(arr.begin(),arr.end());
    vector<vector<int>>ans;
    vector<int>temp;
    func(0,target,arr,n,temp,ans);
    return ans;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
