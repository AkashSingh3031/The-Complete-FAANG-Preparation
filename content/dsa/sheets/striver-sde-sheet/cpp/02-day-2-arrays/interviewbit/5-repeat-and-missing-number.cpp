#include <vector>

using namespace std;

// Class declaration normally supplied by the online judge.
class Solution {
  public:
    vector<int> repeatedNumber(const vector<int> &arr);
};

vector<int> Solution::repeatedNumber(const vector<int> &arr) {
    int missing_no=0, repeating_no=0;
    int n = arr.size();

    int xor1 = arr[0];
    for(int i=1; i<n; i++) {
        xor1 ^= arr[i];
    }
    for(int i=1; i<=n; i++) {
        xor1 ^= i;
    }
    
    int set_bit_no = xor1 & -xor1;
    for(int i=0; i<n; i++) {
        if(set_bit_no & arr[i])
            missing_no ^= arr[i];
        else
            repeating_no ^= arr[i];
    }
    for(int i=1; i<=n; i++) {
        if(set_bit_no & i)
            missing_no ^= i;
        else
            repeating_no ^= i;
    }

    int missing_count = 0;
    for(int i=0; i<n; i++) {
        if(arr[i] == missing_no) {
            missing_count++;
        }
    }
    
    if(missing_count == 0) 
        return {repeating_no, missing_no};
    return {missing_no, repeating_no};
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
