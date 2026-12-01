#include <string>

using namespace std;

class Solution {
public:
    string countAndSay(int n) {
        string res = "1";
        for (int i=1;i<n;i++)
        {
            string temp = "";
            int ct = 1;
            for (int j=0; j<res.length()-1;j++)
            {
                if (res[j] == res[j+1])
                    ct++;
                else
                {
                    temp += (to_string(ct) + res[j]);
                    ct = 1;
                }
            }
            temp += to_string(ct) + res[res.length()-1];
            res = temp;
        }
        return res;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
