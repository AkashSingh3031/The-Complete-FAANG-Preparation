#include <algorithm>
#include <iterator>
#include <string>
#include <vector>

using namespace std;
int minCharsforPalindrome(string str) {
    // Write your code here.
    string input = str + "@";
    reverse(str.begin(),str.end());
    input += str;
    int n = input.size();
    vector<int>lps(n);
    lps[0] = 0;
    for(int i = 1 ; i < n ; ++i){
        int x = lps[i-1];
        while(input[x] != input[i]){
            if(x == 0){
                x = -1;
                break;
            }
            x = lps[x-1];
        }
        lps[i] = x + 1;
    }
    return str.size() - lps[n-1];
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
