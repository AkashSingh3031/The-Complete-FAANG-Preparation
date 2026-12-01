#include <algorithm>
#include <iterator>
#include <unordered_map>
#include <vector>

using namespace std;

vector<int> twoSum(vector<int>& A, int target) {
    
     vector<int> ans;
        unordered_map<int,int> mymap;
        
        for(int i=0; i<A.size(); i++){
            int search = target - A[i];
            
            if(mymap.find(search)==mymap.end()){
                mymap[A[i]] = i;
            }else{
                 ans.push_back(mymap[search]);
                 ans.push_back(i);
                 return ans;
              }
        }  
            
        return ans;
        
    }
 

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
