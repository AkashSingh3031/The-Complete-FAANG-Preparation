#include <vector>

using namespace std;

/*
    Time complexity: O(N)
    Space complexity: O(1)

    Where 'N' is the length of an input array 'A'.
*/

int isAchievable(int n, vector<int> a) {
    // Iterating over an array 'A'.
    for (int i = 0; i < n; i++) {
        // If 'A[i]' is not divisible by 'A[0]'.
        if (a[i] % a[0] != 0) {
            return 0;
        }
    }

    return 1;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
