#include <vector>
#include <algorithm>
#include <array>
#include <iostream>
using namespace std;

int main() {
	// your code goes here
	int total, i, temp;
	cin >> total;

	vector<int> array(total);
	for (i = 0; i < total; i++)
		cin >> array[i];

	for (i = 0; i < total; i += 2)
	{
		if (i + 1 == total)
			break;
		swap(array[i], array[i+1]);
	}
		
	for (i = 0; i < total; i++)
		cout << array[i] << " ";
	return 0;
}