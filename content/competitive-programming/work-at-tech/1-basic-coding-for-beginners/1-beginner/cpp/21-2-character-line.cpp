#include <iostream>
#include <string>
using namespace std;

int main() {
	// your code goes here
	string s = "WORKATTECH";
	for(int i=0; i<10; i=i+2)
		cout << s[i] << s[i+1] << endl;
	return 0;
}