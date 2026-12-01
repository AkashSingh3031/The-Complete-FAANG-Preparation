#include <iostream>
#include <string>

using namespace std;

//<----------------> GFG Question Solution <--------------->

//User function Template for C++
string reverseWord(string str){

  int n = str.size();
  
  for(int i=n; i>=0; i--){
      cout<<str[i];
  }
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
