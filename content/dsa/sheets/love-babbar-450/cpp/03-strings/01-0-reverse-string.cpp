#include <algorithm>
#include <iterator>
#include <vector>

using namespace std;

//Link: https://leetcode.com/problems/reverse-string/
/*
Write a function that reverses a string. The input string is given as an array of characters s.

 

Example 1:

Input: s = ["h","e","l","l","o"]
Output: ["o","l","l","e","h"]*/
class Solution {
public:
    void reverseString(vector<char>& s) {
       reverse(s.begin(), s.end());  
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
