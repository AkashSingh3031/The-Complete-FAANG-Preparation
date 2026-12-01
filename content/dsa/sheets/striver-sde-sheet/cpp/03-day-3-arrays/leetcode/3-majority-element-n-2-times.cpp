#include <algorithm>
#include <vector>

using namespace std;

class Solution {
public:
    int majorityElement(vector<int>& nums) {
        int majority = 0, count = 0;
        
        for(int i = 0; i < nums.size(); i++){
            if(count == 0)
                majority = nums[i];
            if(majority == nums[i]) 
                count++;
            else 
                count--;
        }
        return majority;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
