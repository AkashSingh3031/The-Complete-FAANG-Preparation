#include <functional>
#include <queue>
#include <vector>

using namespace std;
class Kthlargest {
public:
   priority_queue<int,vector<int>,greater<int>>q;
    int size;
    Kthlargest(int k, vector<int> &arr)     
    {
        size=k;
        for(int i=0;i<arr.size();i++)
        {
            q.push(arr[i]);
            if(q.size()>k)
            {
                q.pop();
            }
        }
    }

    void add(int num) {
        q.push(num);
        if(q.size()>size)
        {
            q.pop();
        }
    }

    int getKthLargest() {
      int a= q.top();
     
        return a;
    }

};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
