#include <algorithm>
#include <vector>

using namespace std;

class Solution {
public:
    void merge(vector<int>& nums1, int m, vector<int>& nums2, int n) {
        int l=m-1, r=n-1, k=m+n-1;
        while(l>=0 and r>=0) {
            if(nums1[l] > nums2[r])
                nums1[k--] = nums1[l--];
            else
                nums1[k--] = nums2[r--];
        }
        while(l>=0)
            nums1[k--] = nums1[l--];
        while(r>=0)
            nums1[k--] = nums2[r--];
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
