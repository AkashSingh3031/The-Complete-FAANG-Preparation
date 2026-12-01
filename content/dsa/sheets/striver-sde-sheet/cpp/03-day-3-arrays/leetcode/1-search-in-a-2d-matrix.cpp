#include <vector>

using namespace std;

class Solution {
public:
    bool searchMatrix(vector<vector<int>>& matrix, int target) {
        int row = matrix.size();
        int col = matrix[0].size();
        int left = 0, right = row*col - 1;
        while (left != right){
            int mid = (left + (right-left)/2);
            if (matrix[mid / col][mid % col] < target)
                left = mid + 1;
            else 
                right = mid;
        }
        return matrix[right / col][right % col] == target;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
