#include <vector>
#include <algorithm>
#include <iterator>

using namespace std;

// Node type normally supplied by the online judge.
struct Node {
    int data;
    Node *next;
    Node() : data(), next(nullptr) {}
    Node(int x) : data(x), next(nullptr) {}
    Node(int x, Node *a) : data(x), next(a) {}
};
/********************************

    Following is the class structure of the Node class:
    
    class Node
    {
    	public:
    	    int data;
    	    Node *next;
    	    Node(int data)
    	    {
    	        this->data = data;
    	        this->next = NULL;
    	    }
    };

********************************/


Node *rotate(Node *head, int k) {
     // Write your code here.
    if(head==NULL||head->next==NULL||k==0) 
        return head;
    Node * dumy=head;

    int count=1;
    while(dumy->next!=NULL){
        dumy=dumy->next;
        count++;
    }
    dumy->next=head;
    k=k%count;
    k=count-k;
    while(k--) 
        dumy=dumy->next;
    head=dumy->next;
    dumy->next=NULL;
    return head;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
