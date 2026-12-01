#include <algorithm>
#include <climits>

using namespace std;

/*
Example 1:
    Input: x = 123
    Output: 321

Example 2:
    Input: x = -123
    Output: -321

Example 3:
    Input: x = 120
    Output: 21
*/

class Solution {
public:
    int reverse(int x) {
        long long a=0;
        while(x) {
            a = x%10 + a*10;
            x /= 10;
        }
        return (a > INT_MAX || a < INT_MIN) ? 0 : a;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
