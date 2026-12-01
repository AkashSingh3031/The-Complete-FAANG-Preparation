#include <algorithm>

using namespace std;

/*
    Time complexity: O(1)
    Space complexity: O(1)
*/

int possibleArrangements(int a, int b, int c) {
    // Intializing the variable 'p'.
    int p = max(0, (c + b - a + 2) / 2);
    return max(0, c - p + 1);
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
