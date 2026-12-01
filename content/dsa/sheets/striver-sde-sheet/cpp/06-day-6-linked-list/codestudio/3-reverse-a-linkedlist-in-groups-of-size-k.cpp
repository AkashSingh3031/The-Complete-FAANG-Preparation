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

Node *getListAfterReverseOperation(Node *head, int n, int b[]){
    // Write your code here.
    Node *dummy = new Node(0);
   
    Node *cur = head;
    Node *prev = dummy;
    prev->next = head;
   
    int count = 0;    
    while(cur != NULL and count < n){
        Node *temp1 = cur;
        Node *prev1 = prev;
        int j = b[count];
        if(j>0){
            while(cur != NULL and j>0){
                Node *temp2 = cur;
                cur = cur->next;
                temp2->next = prev1;
                prev1 = temp2;
                j--;
            }
            prev->next = prev1;
            prev = temp1;
            prev->next = cur;
        }
        count++;
   }
   return dummy->next;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
