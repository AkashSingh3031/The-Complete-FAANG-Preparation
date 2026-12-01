#include <algorithm>
#include <string>
#include <vector>

using namespace std;

class Solution {
public:
    int lengthOfLongestSubstring(string s) {
        vector<int> last_seen(256, -1);
        int start =0, longest = 0, n = s.size();
        
        for(int i=0; i<n; i++) {
            char ch = s[i];
            if(last_seen[ch] != -1)
                start = max(start, last_seen[ch]+1);
            last_seen[ch] = i;
            longest = max(longest, i-start+1);
        }
        return longest;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
