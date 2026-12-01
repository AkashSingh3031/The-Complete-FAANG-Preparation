#include <iostream>
#include <string>
using namespace std;

int main() {
	// your code goes here
	string name;
	int age;
	cin >> name;
	cin >> age;
	
	cout << "Hello " << name << "! Next year, you will be " << (age+1) << " years old";
	return 0;
}