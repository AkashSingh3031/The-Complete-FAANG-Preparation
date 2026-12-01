#include <vector>

using namespace std;

 int removeDuplicates(vector<int>& nums) {    
        int k = 0,n = nums.size();
        
        for(int i=0;i<n;i++){
            int j = i;            
            while(j<n and nums[i]==nums[j]){
                j++;
            }
            nums[k++] = nums[i];
            i = j -1;
        }
        return k;
    }

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
