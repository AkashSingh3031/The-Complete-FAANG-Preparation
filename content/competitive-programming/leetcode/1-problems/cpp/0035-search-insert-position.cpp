// LeetCode 35 - Search Insert Position
// https://leetcode.com/problems/search-insert-position/
//
// Lower bound: the first index whose value is >= target. The search range is the
// half-open interval [low, high), so `high` starts at nums.size() (a valid answer when
// the target is larger than every element) and nums[mid] is always in bounds.
#include <cassert>
#include <vector>

using namespace std;

class Solution 
{
  public:
    int searchInsert(vector<int>& nums, int target)
    {
        int low = 0, high = nums.size();
        while (low < high)
        {
            int mid = low + (high - low) / 2;
            if (nums[mid] < target)
                low = mid + 1;
            else
                high = mid;
        }
        return low;
    }
};

int main()
{
    Solution s;
    vector<int> a = {1, 3, 5, 6};
    assert(s.searchInsert(a, 5) == 2);
    assert(s.searchInsert(a, 2) == 1);
    assert(s.searchInsert(a, 7) == 4);
    assert(s.searchInsert(a, 0) == 0);
    vector<int> one = {1}, none;
    assert(s.searchInsert(one, 1) == 0);
    assert(s.searchInsert(one, 2) == 1);
    assert(s.searchInsert(none, 3) == 0);
    return 0;
}
