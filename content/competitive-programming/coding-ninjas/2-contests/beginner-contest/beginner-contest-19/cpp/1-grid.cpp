/*
    Time Complexity : O(1)
    Space Complexity : O(1)
*/
#include<iostream>    
using namespace std;
int maximumGrid(int n, int m, int a, int b, int c, int d) {

    //If 'C' < 'A' or 'D' < 'B'.
    if(c < a || d < b) {
        return -1;
    }

    // Return 'C + D - A - B'. 
    return c + d - a - b;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
