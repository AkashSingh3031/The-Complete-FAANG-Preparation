#include <algorithm>
#include <cmath>

using namespace std;

 int reverse(int x) {
        
        long long sum = 0;
        
        while(x != 0){
            
            sum = sum*10 + x%10;  
            x /= 10;
            
        }
        
        //check whether it is in given range or not
        if(sum > -pow(2,31) && sum < pow(2,31)-1){
            return sum;
        }
        return 0;
    }

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
