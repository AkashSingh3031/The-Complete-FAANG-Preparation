#include <vector>
#include <algorithm>
#include <iostream>
#include <iterator>
#include <string>
#include <unordered_set>
using namespace std;

string isSubset(int a1[], int a2[], int n, int m) ;

int main() {
    int t;
    cin >> t;

    while (t--) {
        int n, m;
        cin >> n >> m;
        vector<int> a1(n); vector<int> a2(m);

        for (int i = 0; i < n; i++) {
            cin >> a1[i];
        }
        for (int i = 0; i < m; i++) {
            cin >> a2[i];
        }

        cout << isSubset(a1.data(), a2.data(), n, m) << endl;
    }
    return 0;
}
// } Driver Code Ends

string isSubset(int a1[], int a2[], int n, int m) {
    unordered_set<int> s;
    for (int i = 0;i < n;i++) {
        s.insert(a1[i]);
    }
    for (int i = 0;i < m;i++) {
        if (s.find(a2[i]) == s.end()) return "No";
    }
    return "Yes";
}