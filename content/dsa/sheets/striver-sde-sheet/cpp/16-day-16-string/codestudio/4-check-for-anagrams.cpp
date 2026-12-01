#include <algorithm>
#include <iterator>
#include <string>

using namespace std;

bool areAnagram(string &str1, string &str2){
    // Write your code here.
    if(str1 == str2)
        return true;
    if(str1.size() != str2.size())
        return false;
    sort(str1.begin(), str1.end());
    sort(str2.begin(), str2.end());
    if(str1 == str2)
        return true;
    return false;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
