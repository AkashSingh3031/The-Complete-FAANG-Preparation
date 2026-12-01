#include <iostream>
#include <string>
using namespace std;

int main() {
	// std::getline replaces gets(), which is not part of C++14 and later
	string str;
	getline(cin, str);

	int count = 0;
	for (char c : str)
		if (c == ' ')
			count++;

	cout << count + 1;
	return 0;
}
