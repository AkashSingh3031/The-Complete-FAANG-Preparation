#include <iterator>
#include <set>

using namespace std;

class MedianFinder {
public:
    MedianFinder() {}
    
    void addNum(int num) {
        nums.insert(num);
        is_even = !is_even;
        if (it == nums.end() || (is_even && (*it) <= num)) it++;
        if (!is_even && (*it) > num) it--;
    }
    
    double findMedian() {
        return (!is_even)? *it : (*it + *prev(it)) / 2.0;
    }
    
private:
    multiset<int> nums;
    multiset<int>::iterator it = nums.begin();
    bool is_even = true;
};

/**
 * Your MedianFinder object will be instantiated and called as such:
 * MedianFinder* obj = new MedianFinder();
 * obj->addNum(num);
 * double param_2 = obj->findMedian();
 */

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
