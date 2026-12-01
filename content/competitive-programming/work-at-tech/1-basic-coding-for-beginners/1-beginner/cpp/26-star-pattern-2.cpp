#include <iostream>
using namespace std;

int main() {
	// your code goes here
	int i, j, n;
    cin >> n;
	for(i = 1; i <= n; i++) {
	    for(j = 1; j <= i; j++)
		    cout << "*";
	    cout << endl;
	}
	return 0;
}