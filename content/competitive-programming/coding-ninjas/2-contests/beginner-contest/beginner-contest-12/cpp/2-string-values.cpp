#include <string>

using namespace std;

/*
    Time Complexity: O(1)
    Space Complexity: O(1)

*/
string solution(long long N, long long X)
{
    // Checking if X is between the range of sum of values which the string of size can have.
    if (N <= X && 26ll * N >= X) {
        return "YES";
    }
    else {
        return "NO";
    }
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
