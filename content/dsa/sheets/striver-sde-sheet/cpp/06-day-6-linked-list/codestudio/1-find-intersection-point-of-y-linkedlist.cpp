#include <vector>
#include <iterator>
#include <map>

using namespace std;

// Node type normally supplied by the online judge.
struct Node {
    int data;
    Node *next;
    Node() : data(), next(nullptr) {}
    Node(int x) : data(x), next(nullptr) {}
    Node(int x, Node *a) : data(x), next(a) {}
};
/****************************************************************
 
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

*****************************************************************/

int findIntersection(Node *firstHead, Node *secondHead)
{
    //Write your code here
    if(firstHead == NULL || secondHead == NULL) 
        return -1;
    Node *cur1 = firstHead, *cur2 = secondHead;
    map<Node*,bool> visited;
    visited[firstHead] = true;
    while(cur1!=NULL) {
        visited[cur1] = true;
        cur1 = cur1->next;
    }
   
    while(cur2!=NULL){
        if(visited[cur2]==true) 
            return cur2->data;
        else
            cur2=cur2->next;
    }
    return -1;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
