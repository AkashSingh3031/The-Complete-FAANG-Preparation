#include <algorithm>
#include <vector>

using namespace std;

class Solution 
{
  public:
    int maxProfit(vector<int>& prices) 
    {
        int buy=prices[0], res=0;
        for(int i=1;i<prices.size();i++)
        {
            res=max(res, prices[i]-buy);
            buy=min(buy, prices[i]);
        }
        return res;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
