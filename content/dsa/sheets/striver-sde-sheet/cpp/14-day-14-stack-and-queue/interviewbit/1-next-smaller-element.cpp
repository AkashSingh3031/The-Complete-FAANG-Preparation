#include <algorithm>
#include <iterator>
#include <stack>
#include <vector>

using namespace std;

// Class declaration normally supplied by the online judge.
class Solution {
  public:
    vector<int> prevSmaller(vector<int> &A);
};

vector<int> Solution::prevSmaller(vector<int> &A) {
    int n = A.size();
    reverse(A.begin(), A.end());
    stack <int> stackk;
    stackk.push(-1);
    vector <int> answer(n);
    for(int i=n-1 ; i>=0 ; i--)
    {
        int value_of_array = A[i];
        while(stackk.top()>=value_of_array){
            stackk.pop();
        }
        answer[i] = stackk.top();
        stackk.push(value_of_array);
    }
    reverse(answer.begin(), answer.end());
    return answer ;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
