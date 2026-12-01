#include <vector>

using namespace std;
vector<int> ninjaAndSortedArrays(vector<int>& arr1, vector<int>& arr2, int m, int n) {
    // Write your code here.
    int l=m-1, r=n-1, k=m+n-1;
    while(l>=0 and r>=0) {
        if(arr1[l] > arr2[r])
            arr1[k--] = arr1[l--];
        else
            arr1[k--] = arr2[r--];
    }
    while(l>=0)
        arr1[k--] = arr1[l--];
    while(r>=0)
        arr1[k--] = arr2[r--];
    return arr1;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
