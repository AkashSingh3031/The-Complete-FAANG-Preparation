#include <algorithm>

using namespace std;

int calculateMinPatforms(int at[], int dt[], int n) {
    // Write your code here.
    sort(at,at+n);
    sort(dt,dt+n);
    int j=0;
    int ans=0;
       
    for(int i=0;i<n;i++)
    {
        if(at[i]<=dt[j])
            ans++;
        else
            j++;
    }
    return ans;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
