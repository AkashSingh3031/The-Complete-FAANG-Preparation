#include <vector>

using namespace std;

/*
    Time complexity: O(N)
    Space complexity: O(N)

    Where 'N' is the input integer 'N'.
*/

vector<int> reArrangeIt(int n) {
    // Initializing an empty vector.
    vector<int> a(n);

    a[0] = n;
    // Updating each value.
    for (int i = 1; i < n; i++) {
        a[i] = i;
    }
    return a;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
