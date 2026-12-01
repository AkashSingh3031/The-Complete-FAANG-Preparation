#include <vector>
#include <algorithm>
#include <iostream>
using namespace std;

bool isPossible(int a[], int n, int cows, int minDist) {
	int cntCows = 1;
	int lastPlacedCow = a[0];
	for (int i = 1; i < n; i++) {
		if (a[i] - lastPlacedCow >= minDist) {
			cntCows++;
			lastPlacedCow = a[i];
		}
	}
	if (cntCows >= cows) 
		return true;
	return false;
	
}

int main() {
	// your code goes here
	int t, n, cows;
	cin >> t;
	while(t--){
		cin >> n >> cows;
		vector<int> a(n);
		for(int i=0; i<n; i++)
			cin >> a[i];
		sort(a.begin(), a.begin() + n);
		int low = 1, high = a[n - 1] - a[0];
		while (low <= high) {
			int mid = (low + (high - low) / 2);
			
			if (isPossible(a.data(), n, cows, mid)) {
				low = mid + 1;
			} else {
				high = mid - 1;
			}
		}
		cout << high << endl;
	}
	return 0;
}