#include <algorithm>
#include <vector>

using namespace std;

// Class declaration normally supplied by the online judge.
class Solution {
  public:
    void sortColors(vector<int> &A);
};

void Solution::sortColors(vector<int> &A) {
    // Do not write main() function.
    // Do not read input, instead use the arguments to the function.
    // Do not print the output, instead return values as specified
    // Still have a doubt. Checkout www.interviewbit.com/pages/sample_codes/ for more details
    int n = A.size();
    int low = 0, mid = 0, high = n-1;
        
    while(mid <= high) {
        switch(A[mid]) {
            case 0:
                swap(A[low++], A[mid++]);
                break;
            case 1:
                mid++;
                break;
            case 2:
                swap(A[mid], A[high--]);
        }
    }
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
