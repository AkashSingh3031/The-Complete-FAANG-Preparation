#include <algorithm>
#include <iterator>
#include <vector>

using namespace std;

void func(int index,int sum,vector<int>arr,vector<int> &sumOfSubsets){
    
    if(index==arr.size()){
        sumOfSubsets.push_back(sum);
        return;
    }
    func(index+1,sum+arr[index],arr,sumOfSubsets);
    func(index+1,sum,arr,sumOfSubsets);
}

vector<int> subsetSum(vector<int> &arr)
{
    // Write your code here
    vector<int>sumOfSubsets;
    func(0,0,arr,sumOfSubsets);
    sort(sumOfSubsets.begin(),sumOfSubsets.end());
    return sumOfSubsets;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
