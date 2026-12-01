#include <vector>
#include <algorithm>
#include <string>

using namespace std;

/*
    Time Complexity: O(N)
    Space Complexity: O(K)

    where 'N' is the length of the string and 'K' is constraint described in the problem.
*/

int kString(int k, string s){
    int n = s.size();

    // Creating a 2-D array 'occ[k][2]'.
    vector<vector<int>> occ(k, vector<int>(2));
    for (int i = 0; i < k; i++){
        for (int j = 0; j < 2; j++){
            occ[i][j] = 0;
        }
    }

    for (int i = 0; i < n; i++){
        if (s[i] == '0'){

            // Incrementing occurrence of 0 at (i % k).
            occ[i % k][0]++;
        }
        else{

            // Incrementing occurrence of 1 at (i % k).
            occ[i % k][1]++;
        }
    }

    // Creating variable 'ans' to store our answer.
    int ans = 0;

    for (int i = 0; i < k; i++){
        
        // We can change those characters that has minimum occurrence.
        ans += min(occ[i][0], occ[i][1]);
    }

    // We are returning the answer here.
    return ans;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
