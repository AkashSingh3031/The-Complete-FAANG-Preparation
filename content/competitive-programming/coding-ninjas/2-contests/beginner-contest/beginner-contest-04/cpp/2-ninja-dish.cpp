#include <algorithm>

using namespace std;

/*
    Time Complexity : O(1)
    Space Complexity : O(1)

*/

int ninjaDish(int a, int b, int c) {

    // Initialise 'ans' as the maximum total dishes possible.
    int ans = 0;

    // Total units of Soup possible.
    int X = min(a, b);

    ans += X;

    // Update the left amount of Pepper.
    b -= X;

    // Add units of Pasta possible.
    ans += min(b, c);

    // Return the final result.
    return ans;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
