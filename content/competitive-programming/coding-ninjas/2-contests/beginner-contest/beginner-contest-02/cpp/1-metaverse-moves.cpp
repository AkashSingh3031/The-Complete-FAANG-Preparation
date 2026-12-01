#include <cmath>

using namespace std;

/*
    Time complexity: O(1)
    Space complexity: O(1)
*/

int isPossibleToReach(int x1, int y1, int x2, int y2, int x, int y) {
    // Checking for both the conditions.
    if (abs(x1 - x2) <= x and abs(y1 - y2) <= y) {
        return 1;
    } else {
        return 0;
    }
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
