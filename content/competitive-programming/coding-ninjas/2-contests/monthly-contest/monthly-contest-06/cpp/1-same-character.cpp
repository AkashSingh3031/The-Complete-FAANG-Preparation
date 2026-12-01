#include <algorithm>
#include <iterator>
#include <string>

using namespace std;

/*
    Time Complexity: O(N*log(N))
    Space Complexity: O(N)

    where 'N' is the length of the string.
*/

int sameCharacter(string s){
    int n = s.size();

    // Storing 's' into another string 'a'.
    string a = s;

    // Sorting the string 'a'.
    sort(a.begin(), a.end());

    // Calculating our answer.
    int ans = 0;
    for (int i = 0; i < n; i++){
        if (s[i] == a[i]){
            ans++;
        }
    }

    // We are returning the answer.
    return ans;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
