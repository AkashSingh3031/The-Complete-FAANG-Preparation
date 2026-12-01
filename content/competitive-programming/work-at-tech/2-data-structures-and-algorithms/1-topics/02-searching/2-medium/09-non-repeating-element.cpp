#include <vector>

using namespace std;

/*
Example:
    1, 1, 2, 3, 3, 4, 4
    Here, ‘2’ appears once and all other elements appear twice.

    findNonRepeatingElement([1, 1, 2, 3, 3, 4, 4]) => 2
*/

int findNonRepeatingElement(vector<int> &arr) {
    // add your logic here
	int n = arr.size();
   	int arrXor = 0;
   	for (int i = 0; i < n; i++) {
       	arrXor = arrXor ^ arr[i];
   	}
   	return arrXor;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
