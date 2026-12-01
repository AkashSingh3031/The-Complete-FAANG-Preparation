// Number of Islands
// https://leetcode.com/problems/number-of-islands/
// Time: O(rows * cols)   Space: O(rows * cols)
#include <algorithm>
#include <climits>
#include <cstdio>
#include <functional>
#include <iostream>
#include <numeric>
#include <queue>
#include <sstream>
#include <stack>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>
using namespace std;

// ---- input helpers (driver only) ----
static string readLine() {
    string line;
    getline(cin, line);
    if (!line.empty() && line.back() == '\r') line.pop_back();
    return line;
}

static vector<string> readLines() {
    int n = stoi(readLine());
    vector<string> v(n);
    for (auto &s : v) s = readLine();
    return v;
}

// ---- solution ----
int solve(vector<string> &grid) {
    int rows = grid.size(), cols = rows ? grid[0].size() : 0, islands = 0;
    const int dr[] = {1, -1, 0, 0}, dc[] = {0, 0, 1, -1};
    for (int r = 0; r < rows; r++)
        for (int c = 0; c < cols; c++) {
            if (grid[r][c] != '1') continue;
            islands++;
            queue<pair<int, int>> q;
            q.push({r, c});
            grid[r][c] = '0';  // mark visited
            while (!q.empty()) {
                auto [cr, cc] = q.front();
                q.pop();
                for (int d = 0; d < 4; d++) {
                    int nr = cr + dr[d], nc = cc + dc[d];
                    if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] == '1') {
                        grid[nr][nc] = '0';
                        q.push({nr, nc});
                    }
                }
            }
        }
    return islands;
}

int main() {
    auto a0 = readLines();
    auto ans = solve(a0);
    cout << ans << "\n";
    return 0;
}
