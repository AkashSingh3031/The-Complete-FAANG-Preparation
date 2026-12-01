#include <cmath>

using namespace std;

double findNthRootOfM(int n, long long m) {
	// Write your code here.
    double t=1.000000/n;
    double ans=pow(m,t);
    return ans;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
