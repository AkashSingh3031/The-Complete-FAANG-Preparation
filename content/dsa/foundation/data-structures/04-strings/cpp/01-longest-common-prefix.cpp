#include <algorithm>
#include <iterator>
#include <string>
#include <vector>

using namespace std;

string longestCommonPrefix(vector<string>& strs) {
        
        //for string the final answer
        string ans = "";
        
        if(strs.size() == 0)
            return "";
        
        //It will return the minimum element
        string s = *min_element(strs.begin(), strs.end());
        
        for(int i=0; i<s.size(); i++){
            for(int j=0; j<strs.size(); j++){
                if(s[i] != strs[j][i]){
                    return ans;
                }
            }
            ans.push_back(s[i]);
        }
        
          return ans;     
    }

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
