// Detect a cycle in an undirected graph using DFS.
// (LeetCode has no free problem with exactly this statement; the closest are
//  261 Graph Valid Tree and 684 Redundant Connection.)
//
// DFS from every unvisited vertex, passing along the vertex we came from. Reaching a
// visited neighbour other than that parent closes a cycle. Time O(V + E), space O(V).
// The recursion depth is at most V; for very deep graphs use the BFS version.
#include <cassert>
#include <vector>

using namespace std;

class Solution {
    bool dfs(int node, int parent, const vector<vector<int>>& adj, vector<bool>& visited) {
        visited[node] = true;
        for (int next : adj[node]) {
            if (!visited[next]) {
                if (dfs(next, node, adj, visited)) return true;
            } else if (next != parent) {
                return true;
            }
        }
        return false;
    }

public:
    // n vertices labelled 0..n-1, edges[i] = {u, v}. No parallel edges or self-loops.
    bool hasCycle(int n, const vector<vector<int>>& edges) {
        vector<vector<int>> adj(n);
        for (const auto& e : edges) {
            adj[e[0]].push_back(e[1]);
            adj[e[1]].push_back(e[0]);
        }
        vector<bool> visited(n, false);
        for (int start = 0; start < n; start++)
            if (!visited[start] && dfs(start, -1, adj, visited)) return true;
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
