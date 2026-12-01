#include <algorithm>
#include <climits>
#include <iterator>
#include <list>
#include <set>
#include <unordered_map>
#include <utility>
#include <vector>

using namespace std;

vector<int> dijkstra(vector<vector<int>> &vec, int vertices, int edges, int source) {
   
    unordered_map<int,list<pair<int,int>>> adj;
    for(int i=0;i<edges;i++)
    {
        int u=vec[i][0];
        int v=vec[i][1];
        int w=vec[i][2];
        adj[u].push_back({v,w});
        adj[v].push_back({u,w});
    }
    vector<int> dist(vertices,INT_MAX);
    set<pair<int,int>> st;
    
    dist[source]=0;
    st.insert({0,source});
    
    while(!st.empty())
    {
        auto top= *(st.begin());
        int nodeDistance=top.first;
        int topNode=top.second;
        st.erase(st.begin());
        
        for(auto i: adj[topNode])
        {
            if(nodeDistance + i.second < dist[i.first])
            {
                auto record=st.find({dist[i.first],i.first});
                if(record!=st.end())
                {
                    st.erase(record);
                }
                dist[i.first]=nodeDistance +i.second;
                st.insert({dist[i.first],i.first});
            }
        }
        
        
    }
    return dist;
    
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
