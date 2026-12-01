#include <algorithm>
#include <iterator>
#include <unordered_map>
#include <vector>

using namespace std;
int LongestSubsetWithZeroSum(vector < int > arr) {
     // Write your code here
     int n = arr.size();
     unordered_map<int ,int> mp;
     int sum = 0;
     int maxi = 0;
     for(int i = 0 ;i<n ; i++){
         sum+= arr[i];
         if(sum == 0){
             maxi = i + 1;
         }else{
             if(mp.find(sum) != mp.end()){
                 maxi = max(maxi , i-mp[sum]);
             }
             else{
                 mp[sum] = i;
             }
         }
     }
     return maxi;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
