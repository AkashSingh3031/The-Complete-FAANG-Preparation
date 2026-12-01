#include <vector>

using namespace std;

bool findTargetInMatrix(vector < vector < int >> & mat, int m, int n, int target) {
    // Write your code here.
    int left = 0, right = m*n-1;
    while(left != right) {
        int mid = (left + (right - left)/2);
        if(mat[mid/n][mid%n] < target)
            left = mid+1;
        else
            right = mid;
    }
    return mat[right/n][right%n] == target;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
