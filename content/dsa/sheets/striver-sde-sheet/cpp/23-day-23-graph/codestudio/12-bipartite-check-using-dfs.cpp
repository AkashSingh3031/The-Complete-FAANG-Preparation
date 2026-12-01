#include <vector>

using namespace std;
bool dfs(int node,vector<int>adj[],vector<int>&color){
    for(auto it:adj[node]){
        if(color[it]==-1){
            color[it] = 1-color[node];
            if(!dfs(it,adj,color))return false;
        }else if(color[it]==color[node])return false;
    }
    return true;
}

bool isGraphBirpatite(vector<vector<int>> &edges) {
	// Write your code here.
    int n = edges.size();
    vector<vector<int>> adj_storage(n); vector<int> *adj = adj_storage.data();
    for(int i=0;i<n;i++){
        for(int j =0;j<n;j++){
            if(edges[i][j]==1){
                adj[i].push_back(j);
                adj[j].push_back(i);
            }
        }
    }
    vector<int>color(n,-1);
    for(int i =0;i<n;i++){
        if(color[i]==-1){
            color[i] = 1;
            if(!dfs(i,adj,color))return false;
        }
    }
    return true;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
