#include <cmath>
#include <vector>

using namespace std;



/* 
    Solution by Rahul Surana
    
    ***********************************************************


Given an integer array nums of length n where all the integers of nums are in the range [1, n] 
and each integer appears once or twice, return an array of all the integers that appears twice.

You must write an algorithm that runs in O(n) time and uses only constant extra space.



    ***********************************************************
*/


class Solution {
public:
    vector<int> findDuplicates(vector<int>& nums) {
        vector<int> ans;
        for(int i=0;i<nums.size();i++){
            nums[abs(nums[i])-1]=-nums[abs(nums[i])-1];
            // cout << nums[abs(nums[i])-1] <<" "<<nums[i] << "\n";
            if(nums[abs(nums[i])-1]>0)
                ans.push_back(abs(nums[i]));
            
          }
        return ans;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
