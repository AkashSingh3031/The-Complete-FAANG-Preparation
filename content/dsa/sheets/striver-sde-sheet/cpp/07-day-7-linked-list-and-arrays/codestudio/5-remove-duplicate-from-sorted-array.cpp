#include <vector>

using namespace std;

int removeDuplicates(vector<int> &arr, int n) {
	// Write your code here.
    if(arr.size() == 0)
        return 0;
    int m = 1;
    for(int i =1; i < arr.size(); i++){
        if(arr[i] > arr[m-1]){
            arr[m] = arr[i];
            m++;
        }
    }
    return m;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
