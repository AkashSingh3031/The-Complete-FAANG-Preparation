#include <vector>

using namespace std;

class Solution {
public:
    int removeDuplicates(vector<int>& nums) {
        if(nums.size() == 0)
            return 0;
        int m=1;
        for(int i=1; i<nums.size(); i++) {
            if(nums[i] > nums[m-1]){
                nums[m] = nums[i];
                m++;
            }
        }
        return m;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
