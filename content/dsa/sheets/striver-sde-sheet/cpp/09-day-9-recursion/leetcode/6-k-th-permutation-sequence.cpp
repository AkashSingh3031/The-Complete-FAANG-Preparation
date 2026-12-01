#include <iterator>
#include <string>
#include <vector>

using namespace std;

class Solution {
public:
    string getPermutation(int n, int k) {
        vector<int>arr;
        string ans="";
        int fact=1;

        for(int i=1;i<n;i++){
            fact=fact*i;
            arr.push_back(i);
        }
        arr.push_back(n);
        k=k-1;

        while(true){
            ans=ans+to_string(arr[k/fact]);
            arr.erase(arr.begin()+k/fact);
            if(arr.size()==0){
                break;
            }
            k=k%fact;
            fact=fact/arr.size();
        }
        return ans;  
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
