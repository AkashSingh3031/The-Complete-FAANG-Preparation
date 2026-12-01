#include <stack>
#include <string>

using namespace std;

bool isValidParenthesis(string expression)
{
    // Write your code here.
    stack<char> st;
    for(auto i:expression)  
    {
        if(i=='(' or i=='{' or i=='[') 
            st.push(i);
        else
        {
            if(st.empty() or (st.top()=='(' and i!=')') or (st.top()=='{' and i!='}') or (st.top()=='[' and i!=']')) 
                return false;
            st.pop();
        }
    }
    return st.empty();
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
