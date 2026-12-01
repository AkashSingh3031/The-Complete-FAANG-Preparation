// Detect a cycle in an undirected graph using BFS.
// (LeetCode has no free problem with exactly this statement; the closest are
//  261 Graph Valid Tree and 684 Redundant Connection.)
//
// BFS from every unvisited vertex, remembering the parent each vertex was reached from.
// Meeting an already-visited neighbour that is NOT the parent means there is a second
// route to it, i.e. a cycle. Time O(V + E), space O(V).
#include <cassert>
#include <queue>
#include <utility>
#include <vector>

using namespace std;

class Solution {
public:
    // n vertices labelled 0..n-1, edges[i] = {u, v}. No parallel edges or self-loops.
    bool hasCycle(int n, const vector<vector<int>>& edges) {
        vector<vector<int>> adj(n);
        for (const auto& e : edges) {
            adj[e[0]].push_back(e[1]);
            adj[e[1]].push_back(e[0]);
        }
        vector<bool> visited(n, false);
        for (int start = 0; start < n; start++) {
            if (visited[start]) continue;
            queue<pair<int, int>> q;  // {vertex, parent}
            q.push({start, -1});
            visited[start] = true;
            while (!q.empty()) {
                auto [node, parent] = q.front();
                q.pop();
                for (int next : adj[node]) {
                    if (!visited[next]) {
                        visited[next] = true;
                        q.push({next, node});
                    } else if (next != parent) {
                        return true;
                    }
                }
            }
        }
        return false;
    }
};

int main() {
    Solution s;
    assert(s.hasCycle(3, {{0, 1}, {1, 2}, {2, 0}}));            // triangle
    assert(!s.hasCycle(4, {{0, 1}, {1, 2}, {2, 3}}));           // path
    assert(!s.hasCycle(1, {}));                                 // single vertex
    assert(!s.hasCycle(5, {{0, 1}, {2, 3}}));                   // forest
    assert(s.hasCycle(6, {{0, 1}, {2, 3}, {3, 4}, {4, 5}, {5, 2}}));  // cycle in 2nd component
    assert(!s.hasCycle(5, {{0, 1}, {0, 2}, {0, 3}, {0, 4}}));   // star
    return 0;
}
