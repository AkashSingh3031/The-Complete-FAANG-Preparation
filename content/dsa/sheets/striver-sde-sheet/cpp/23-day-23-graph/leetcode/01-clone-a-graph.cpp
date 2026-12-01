#include <vector>
#include <algorithm>
#include <unordered_map>

using namespace std;

// Node type normally supplied by the online judge.
struct Node {
    int val;
    int count;
    Node *next;
    std::vector<Node *> neighbors;
    Node() : val(), count(0), next(nullptr) {}
    Node(int x) : val(x), count(0), next(nullptr) {}
    Node(int x, Node *a) : val(x), count(0), next(a) {}
    Node(int x, std::vector<Node *> c) : val(x), count(0), next(nullptr), neighbors(c) {}
};

/*
// Definition for a Node.
class Node {
public:
    int val;
    vector<Node*> neighbors;
    Node() {
        val = 0;
        neighbors = vector<Node*>();
    }
    Node(int _val) {
        val = _val;
        neighbors = vector<Node*>();
    }
    Node(int _val, vector<Node*> _neighbors) {
        val = _val;
        neighbors = _neighbors;
    }
};
*/


class Solution {
    unordered_map <Node*, Node*> clone;
public:
    Node* cloneGraph(Node* node) {
        if (!node) 
            return NULL;
        if (clone.count(node))
            return clone[node];
        Node* foo = new Node(node->val);
        clone[node] = foo;
        for (auto n : node->neighbors) {
            foo->neighbors.push_back(cloneGraph(n)); 
        }
        return foo;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
