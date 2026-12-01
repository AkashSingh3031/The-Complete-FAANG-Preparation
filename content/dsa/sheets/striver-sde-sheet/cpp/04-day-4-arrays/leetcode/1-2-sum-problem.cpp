#include <algorithm>
#include <iterator>
#include <unordered_map>
#include <vector>

using namespace std;

class Solution
{
  public:
    vector<int> twoSum(vector<int>& nums, int target)
    {
        unordered_map<int, int> seen;
        for(int i=0; i<nums.size(); i++)
        {
            int firstNumber = nums[i], secondNumber = target-firstNumber;  // firstNumber + secondNumber = target
            
            if(seen.find(secondNumber) != seen.end())
                return {seen[secondNumber], i};
            else
                seen[firstNumber] = i;
        }
        return {};
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
