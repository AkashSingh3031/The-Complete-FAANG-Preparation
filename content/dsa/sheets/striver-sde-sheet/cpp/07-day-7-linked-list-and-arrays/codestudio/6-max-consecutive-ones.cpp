#include <algorithm>
#include <vector>

using namespace std;

int consecutiveOnes(vector<int>& arr){
    //Write your code here.
    int total = 0;
    int res = 0;
        
    for(auto n : arr) {
        if(n == 1) {
            total++;
            res = max(res, total);
        } 
        else {
            total = 0;
        }
    }
    return res;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
