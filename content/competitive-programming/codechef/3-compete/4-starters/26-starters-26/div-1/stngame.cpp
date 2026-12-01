// CodeChef Starters 26 - Stone Game (STNGAME)
// https://www.codechef.com/problems/STNGAME
//
// Alice and Bob each hold N lettered stones and alternately place one stone on any
// empty index of a string S of length 2N (Alice first). Alice wants S lexicographically
// smallest, Bob wants it largest. Print S under optimal play.
//
// Greedy (the leftmost empty index is the most valuable one):
//   * Alice: if her smallest stone is smaller than Bob's largest remaining stone, she
//     puts it on the leftmost empty index. Otherwise every stone she has is >= every
//     stone Bob has, so she dumps her LARGEST stone on the rightmost empty index.
//   * Bob mirrors this: if his largest stone beats Alice's smallest he takes the
//     leftmost index with it, otherwise he dumps his SMALLEST stone on the rightmost.
// Time O(N log N) per test for the sort, O(N) for the simulation.
#include <algorithm>
#include <iostream>
#include <string>
using namespace std;

string play(string a, string b) {
    int n = (int)a.size();
    sort(a.begin(), a.end());           // Alice: a[al] smallest ... a[ar] largest
    sort(b.begin(), b.end());           // Bob:   b[bl] smallest ... b[br] largest
    int al = 0, ar = n - 1, bl = 0, br = n - 1;
    string s(2 * n, '?');
    int left = 0, right = 2 * n - 1;
    for (int turn = 0; turn < 2 * n; turn++) {
        if (turn % 2 == 0) {            // Alice
            if (bl <= br && a[al] < b[br]) s[left++] = a[al++];
            else s[right--] = a[ar--];
        } else {                        // Bob
            if (al <= ar && b[br] > a[al]) s[left++] = b[br--];
            else s[right--] = b[bl++];
        }
    }
    return s;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t;
    if (!(cin >> t)) return 0;
    while (t--) {
        int n;
        string a, b;
        cin >> n >> a >> b;
        cout << play(a, b) << '\n';
    }
    return 0;
}
