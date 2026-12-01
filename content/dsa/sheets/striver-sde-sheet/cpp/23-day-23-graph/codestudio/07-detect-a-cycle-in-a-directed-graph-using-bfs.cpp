#include <algorithm>
#include <list>
#include <queue>
#include <unordered_map>
#include <utility>
#include <vector>

using namespace std;
int detectCycleInDirectedGraph(int n, vector < pair < int, int >> & edges) {
    // Write your code here.
    unordered_map<int,list<int> > adj ; 
    for( int i =0 ; i < edges.size();i++)
    {
        int u = edges[i].first - 1; 
        int v = edges[i].second - 1; 
        adj[u].push_back(v);     
    }
    
    vector<int> indegree(n);
    
    for( auto i : adj)
    {
        for ( auto j : i.second)
            indegree[j]++; 
    }
    queue<int> q;
    for( int i =0 ; i < n; i++)
    {
        if(indegree[i]==0)
            q.push(i);   
    }
    
    int count =0;
    while(!q.empty()){
        int front = q.front();
        q.pop();
        
        count++;
        
        for(auto neighbour: adj[front]){
            indegree[neighbour]--;
            if(indegree[neighbour] == 0){
                q.push(neighbour);
            }
        }
    }
    if(count == n){
        return false;
    }
    else{
        return true;
    }
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
