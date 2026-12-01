#include <vector>
#include <iterator>

using namespace std;

// Node type normally supplied by the online judge.
template <typename T>
struct LinkedListNode {
    T data;
    LinkedListNode<T> *next;
    LinkedListNode() : data(), next(nullptr) {}
    LinkedListNode(T x) : data(x), next(nullptr) {}
    LinkedListNode(T x, LinkedListNode<T> *a) : data(x), next(a) {}
};
/****************************************************************

    Following is the class structure of the LinkedListNode class:

    template <typename T>
    class LinkedListNode
    {
    public:
        T data;
        LinkedListNode<T> *next;
        LinkedListNode(T data)
        {
            this->data = data;
            this->next = NULL;
        }
    };

*****************************************************************/

LinkedListNode<int>* removeKthNode(LinkedListNode<int> *head, int K)
{
    // Write your code here.
   LinkedListNode<int> *start=new LinkedListNode<int>(1);
   LinkedListNode<int> *fast=start;
   LinkedListNode<int> *slow=start;
   start->next=head;
   
    if(head==NULL || K==0)
       return head;

   for(int i=1;i<=K;i++)
       fast=fast->next;

   while(fast->next!=NULL) {
       fast=fast->next;
       slow=slow->next;
   }
   slow->next=slow->next->next;
   return start->next;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
