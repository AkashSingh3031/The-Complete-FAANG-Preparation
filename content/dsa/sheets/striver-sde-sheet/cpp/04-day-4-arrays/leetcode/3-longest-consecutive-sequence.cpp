#include <algorithm>
#include <unordered_set>
#include <vector>

using namespace std;

class Solution {
public:
    int longestConsecutive(vector<int>& nums) {
        unordered_set<int> num;
        int ans = 0;
        
        for(int i : nums) {
            num.insert(i);
        }
        
        for(int i : nums) {
            if(!num.count(i-1)) {
                int count = 1;
                while(num.count(i+count)) {
                    count++;
                }
                ans = max(ans, count);
            }
        }
        return ans;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
