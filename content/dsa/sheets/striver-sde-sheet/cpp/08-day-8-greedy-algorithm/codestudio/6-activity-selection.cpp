#include <algorithm>
#include <iterator>
#include <vector>

using namespace std;

struct job{
    int start; 
    int end;
};
bool comp(struct job a, struct job b){
    return (a.end < b.end);
}

int maximumActivities(vector<int> &start, vector<int> &finish) {
    // Write your code here.
    int n=start.size();
    vector<struct job> v(n);
    
    for(int i=0; i<n; i++){
        v[i].start = start[i];
        v[i].end = finish[i];
    }
    
    sort(v.begin(), v.begin() + n, comp);
    int ans = 1;
    int end = v[0].end;
    for(int i=1; i<n; i++){
        if(v[i].start >= end){
            end = v[i].end;
            ans++;
        }
    }
    return ans;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
