#include<stack>
#include <vector>

using namespace std;

vector<int> nextSmallerElement(vector<int> &arr, int n)
{
    // first we create a stack 
    stack <int> stackk;
    stackk.push(-1);
    vector <int> answer(n);
    for(int i=n-1 ; i>=0 ; i--)
    {
        int value_of_array = arr[i];
        while(stackk.top()>=value_of_array){
            stackk.pop();
        }
        answer[i] = stackk.top();
        stackk.push(value_of_array);
    }
    return answer ;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
