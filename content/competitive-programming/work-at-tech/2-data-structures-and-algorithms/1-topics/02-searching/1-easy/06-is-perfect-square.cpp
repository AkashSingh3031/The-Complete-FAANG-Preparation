using namespace std;

/*
Example:
    isPerfectSquare(25) => true
    isPerfectSquare(30) => false
*/

bool searchRoot(int low, int high, int num) {
   	if (high >= low) {
       	int mid = (low + (high - low) / 2);
       	int square = mid * mid;
       	if (square == num) {
           	return true;
       	} 
		else if (square > num) {
           	return searchRoot(low, mid - 1, num);
       	} 
		else {
           	return searchRoot(mid + 1, high, num);
       	}
   	}
   	return false;
}

bool isPerfectSquare(int num) {
   	int maxVal = 10000; // To avoid overflow while computing square
   	return searchRoot(1, maxVal, num);
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
