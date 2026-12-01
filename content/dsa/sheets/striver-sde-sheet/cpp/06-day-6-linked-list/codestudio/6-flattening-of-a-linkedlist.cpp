#include <vector>
#include <algorithm>
#include <iterator>

using namespace std;

// Node type normally supplied by the online judge.
struct Node {
    int data;
    Node *next;
    Node *child;
    Node() : data(), next(nullptr), child(nullptr) {}
    Node(int x) : data(x), next(nullptr), child(nullptr) {}
    Node(int x, Node *a, Node *b) : data(x), next(a), child(b) {}
};
/****************************************************************

    Following is the class structure of the Node class:

class Node {
public:
	int data;
	Node* next;
	Node* child;

	Node(int data) {
		this->data = data;
		this->next = NULL;
		this->child = NULL;
	}
};

*****************************************************************/
Node* merge(Node* a , Node* b){
    if(a == NULL) return b;
    if(b == NULL) return a;
    
    Node* result;
    if(a->data < b->data){
        result = a;
        result->child = merge(a->child , b);
    }
    else{
        result = b;
        result->child = merge(a,b->child);
    }
    result->next = NULL;
    return result;
}

Node* flattenLinkedList(Node* head) 
{
    // Write your code here
    if(head == NULL || head->next == NULL)
        return head;
    return merge(head , flattenLinkedList(head->next));
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
