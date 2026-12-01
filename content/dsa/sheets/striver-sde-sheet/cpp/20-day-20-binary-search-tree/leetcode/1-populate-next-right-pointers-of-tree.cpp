#include <vector>
#include <iterator>
#include <queue>

using namespace std;

// Node type normally supplied by the online judge.
struct Node {
    int data;
    Node *next;
    Node *left;
    Node *right;
    Node() : data(), next(nullptr), left(nullptr), right(nullptr) {}
    Node(int x) : data(x), next(nullptr), left(nullptr), right(nullptr) {}
    Node(int x, Node *a, Node *b) : data(x), next(a), left(b), right(nullptr) {}
};

/*
// Definition for a Node.
class Node {
public:
    int val;
    Node* left;
    Node* right;
    Node* next;

    Node() : val(0), left(NULL), right(NULL), next(NULL) {}

    Node(int _val) : val(_val), left(NULL), right(NULL), next(NULL) {}

    Node(int _val, Node* _left, Node* _right, Node* _next)
        : val(_val), left(_left), right(_right), next(_next) {}
};
*/

class Solution {
public:
    Node* connect(Node* root) {
        if(!root) return nullptr;
        queue<Node*> q;
        q.push(root);        
        while(size(q)) {
            Node* rightNode = nullptr; 
            for(int i = size(q); i; i--) {     
                auto cur = q.front(); q.pop(); 
                cur -> next = rightNode;  
                rightNode = cur; 
                if(cur -> right)            
                    q.push(cur -> right),    
                    q.push(cur -> left); 
            }
        }
        return root;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
