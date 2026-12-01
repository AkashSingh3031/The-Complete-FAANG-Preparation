#include <stack>

using namespace std;

class MyQueue {
public:
    stack<int>s;
    stack<int>temp;
    
    MyQueue() { }
    
    void push(int x) {
        while(!s.empty()) {
            temp.push(s.top());
            s.pop();
        }
        temp.push(x);
        while(!temp.empty()) {
            s.push(temp.top());
            temp.pop();
        }
    }
    
    int pop() {
        int p=s.top();
        s.pop();
        return p;
    }
    
    int peek() {
        return s.top();
    }
    
    bool empty() {
        return s.empty();
    }
};

/**
 * Your MyQueue object will be instantiated and called as such:
 * MyQueue* obj = new MyQueue();
 * obj->push(x);
 * int param_2 = obj->pop();
 * int param_3 = obj->peek();
 * bool param_4 = obj->empty();
 */

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
