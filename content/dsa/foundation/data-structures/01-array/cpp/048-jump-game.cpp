#include <vector>

using namespace std;

class Solution {
public:
    bool canJump(vector<int>& nums) {
        int n = nums.size();
        int goodIndx = n-1;
        for(int i=n-2;i>=0;i--){
            
            if(i+nums[i]>=goodIndx){
                goodIndx = i;
            }
            
        }
        
        if(goodIndx == 0){
            return true;
        }else{
            return false;
        }
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
