#include <algorithm>

using namespace std;

long getTrappedWater(long *a, int n){
    // Write your code here.
    long l = 0, r = n-1, level = 0, water = 0;
    while (l < r) {
        long lower = a[a[l] < a[r] ? l++ : r--];
        level = max(level, lower);
        water += level - lower;
    }
    return water;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
