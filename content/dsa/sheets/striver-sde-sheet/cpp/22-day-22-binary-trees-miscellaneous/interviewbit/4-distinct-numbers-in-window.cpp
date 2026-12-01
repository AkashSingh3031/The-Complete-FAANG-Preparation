#include <unordered_map>
#include <vector>

using namespace std;

// Class declaration normally supplied by the online judge.
class Solution {
  public:
    vector<int> dNums(vector<int> &A, int B);
};

vector<int> Solution::dNums(vector<int> &A, int B) {
    unordered_map<int,int> m;
    vector<int> v;
    for(int i = 0;i<B;i++){
        m[A[i]]++;
    }
    v.push_back(m.size());
   
    for(int i = B;i<A.size();i++){
       
        m[A[i-B]]--;
   
        if( m[A[i-B]] == 0) {
         
            m.erase( A[i-B]);
           
        }
        m[A[i]]++;
        v.push_back(m.size());
    }
   
    return v;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
