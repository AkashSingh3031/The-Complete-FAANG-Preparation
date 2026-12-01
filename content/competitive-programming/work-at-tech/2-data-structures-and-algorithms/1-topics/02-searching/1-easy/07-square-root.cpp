using namespace std;

/*
Exampl-1:
    n: 16
    Answer: 4

Exampl-2:
    n: 12
    Answer: 3
    
Exampl-3:
    n: 0
    Answer: 0
*/

int searchRoot(int num) {
    // add your logic here
	if (num == 0 || num == 1) {
       return num;
   	}
       
   	int low = 1, high = num, mid, ans = 1;
   	while (low <= high) {
       	mid = (low + (high - low) / 2);
       	if (mid <= num / mid) {
           	low = mid + 1;
           	ans = mid;
       	} 
		else {
           	high = mid - 1;
       	}
   	}
   	return ans;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
