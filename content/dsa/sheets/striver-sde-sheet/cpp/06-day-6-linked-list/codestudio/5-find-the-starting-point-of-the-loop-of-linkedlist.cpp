#include <vector>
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

Node *firstNode(Node *head)
{
    // Write your code here.
    if(head==NULL || head->next == NULL)
       return NULL;

   Node *slow = head;
   Node *fast = head;
   while(fast->next and fast->next->next){
       slow=slow->next;
       fast=fast->next->next;
       if(slow==fast)
           break;
   }
   if(slow!=fast)
       return NULL;
   slow=head;
   while(slow!=fast){
       slow=slow->next;
       fast=fast->next;
   }
   return slow;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
