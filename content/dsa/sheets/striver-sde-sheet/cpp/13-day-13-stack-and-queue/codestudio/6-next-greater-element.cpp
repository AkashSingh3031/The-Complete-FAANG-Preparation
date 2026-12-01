#include <stack>
#include <vector>
using namespace std;
 vector < int > nextGreater(vector < int > & nums,int n) {
      vector < int > nge(n, -1);
      stack < int > st;
      for (int i = n - 1; i >= 0; i--) {
          while (!st.empty() && st.top() <= nums[i ]) {
              st.pop();
          }
          if (i < n) {
              if (!st.empty()) 
                  nge[i] = st.top();
          }
          st.push(nums[i]);
      }
      return nge;
    
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
