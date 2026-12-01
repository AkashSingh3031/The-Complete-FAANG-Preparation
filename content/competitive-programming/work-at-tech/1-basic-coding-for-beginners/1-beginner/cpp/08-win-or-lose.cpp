#include <vector>
#include <algorithm>
#include <iostream>
using namespace std;

int main() {
	// your code goes here
	int n;
	cin >> n;
	vector<int> arr(n);
	for(int i=0; i<n; i++)
		cin >> arr[i];
	sort(arr.begin(), arr.begin() + n);
	if(arr[n-1] % 2 == 0)
		cout << "WON";
	else 
		cout << "LOST";
	return 0;
}