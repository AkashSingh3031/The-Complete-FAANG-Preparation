// Course Schedule
// https://leetcode.com/problems/course-schedule/
// Time: O(V + E)   Space: O(V + E)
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

static int readInt() { return stoi(readLine()); }

static vector<vector<int>> readMatrix() {
    int n = stoi(readLine());
    vector<vector<int>> m(n);
    for (auto &row : m) {
        istringstream in(readLine());
        int x;
        while (in >> x) row.push_back(x);
    }
    return m;
}

// ---- solution ----
bool solve(int numCourses, vector<vector<int>> &prerequisites) {
    vector<vector<int>> unlocks(numCourses);
    vector<int> indegree(numCourses, 0);
    for (auto &p : prerequisites) {
        unlocks[p[1]].push_back(p[0]);  // p[1] must come before p[0]
        indegree[p[0]]++;
    }
    queue<int> ready;
    for (int c = 0; c < numCourses; c++)
        if (indegree[c] == 0) ready.push(c);
    int taken = 0;
    while (!ready.empty()) {
        int c = ready.front();
        ready.pop();
        taken++;
        for (int next : unlocks[c])
            if (--indegree[next] == 0) ready.push(next);
    }
    return taken == numCourses;
}

int main() {
    auto a0 = readInt();
    auto a1 = readMatrix();
    auto ans = solve(a0, a1);
    cout << (ans ? "true" : "false") << "\n";
    return 0;
}
