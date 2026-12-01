#include <algorithm>
#include <iterator>
#include <vector>

using namespace std;

/*
Example:
    Array: [6, -8, 3, -1, 4]
    Answer: [1, 9, 16, 36, 64]
*/

vector<int> getSquareSortedArray(vector<int> &arr) {
    // add your logic here
	for (int i = 0; i < arr.size(); i++) {
       	arr[i] *= arr[i];
   	}
   	sort (arr.begin(), arr.end());
   	return arr;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
