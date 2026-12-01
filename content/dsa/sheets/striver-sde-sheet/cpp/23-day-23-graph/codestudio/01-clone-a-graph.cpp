#include <vector>

using namespace std;

// Node type normally supplied by the online judge.
struct graphNode {
    int data;
    graphNode *next;
    std::vector<graphNode *> neighbours;
    graphNode() : data(), next(nullptr) {}
    graphNode(int x) : data(x), next(nullptr) {}
    graphNode(int x, graphNode *a) : data(x), next(a) {}
    graphNode(int x, std::vector<graphNode *> c) : data(x), next(nullptr), neighbours(c) {}
};

/***************************************************************************

	Class for graph node is as follows:

	class graphNode
	{
		public:
    		int data;
    	vector<graphNode *> neighbours;
    	graphNode()
    	{
        	data = 0;
        	neighbours = vector<graphNode *>();
    	}

    	graphNode(int val)
    	{
        	data = val;
        	neighbours = vector<graphNode *>();
    	}

    	graphNode(int val, vector<graphNode *> neighbours)
    	{
        	data = val;
        	this->neighbours = neighbours;
    	}
	};

******************************************************************************/
void dfs(graphNode* node,graphNode* root,vector<graphNode*> &visited){
    for(auto n:node->neighbours){
        if(visited[n->data]==NULL){
            graphNode* newNode=new graphNode(n->data);
            visited[n->data]=newNode;
            (root->neighbours).push_back(newNode);
            dfs(n,newNode,visited);
        }
        else (root->neighbours).push_back(visited[n->data]);
    }
}

graphNode *cloneGraph(graphNode *node)
{
    if(!node)return node;
    vector<graphNode*> visited(100005,NULL);
    graphNode* root=new graphNode(node->data);
    visited[node->data]=root;
    dfs(node,root,visited);
    return root;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
