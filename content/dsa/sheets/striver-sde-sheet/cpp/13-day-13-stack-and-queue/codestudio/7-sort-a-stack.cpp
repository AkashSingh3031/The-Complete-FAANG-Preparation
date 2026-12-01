#include <stack>

using namespace std;

void sortedInsert(stack<int> &s, int num) {
    if(s.empty() || (!s.empty() && s.top() <num )) {
        s.push(num);
        return;
    }
    
    int n = s.top();
    s.pop();
    sortedInsert(s,num);
    s.push(n);
    
}

void sortStack(stack<int> &s)
{
    if(s.empty()){
        return;
    }
    
    int num = s.top();
    s.pop();    
    sortStack(s);
    sortedInsert(s,num);
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
