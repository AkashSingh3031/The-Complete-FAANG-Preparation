#include <algorithm>

using namespace std;

/*
    Time Complexity: O(1)
    Space Complexity: O(1)

*/


int maximumDistance(int n, int m, int x, int y) {

    // Return the value of the formula as mentioned in the editorial.
    return max(x - 1, n - x) + max(y - 1, m - y);
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
