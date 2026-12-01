#include <vector>
#include <iterator>
#include <map>

using namespace std;

// Node type normally supplied by the online judge.
template <typename T>
struct LinkedListNode {
    T data;
    LinkedListNode<T> *next;
    LinkedListNode<T> *random;
    LinkedListNode() : data(), next(nullptr), random(nullptr) {}
    LinkedListNode(T x) : data(x), next(nullptr), random(nullptr) {}
    LinkedListNode(T x, LinkedListNode<T> *a, LinkedListNode<T> *b) : data(x), next(a), random(b) {}
};
/*************************************************************

    Following is the LinkedListNode class structure

    template <typename T>   
    class LinkedListNode
    {
        public:
        T data;
        LinkedListNode<T> *next;
        LinkedListNode<T> *random;
        LinkedListNode(T data)
        {
            this->data = data;
            this->next = NULL;
        }
    };

*************************************************************/

LinkedListNode<int> *cloneRandomList(LinkedListNode<int> *head)
{
    // Write your code here.
    map<LinkedListNode<int>*, LinkedListNode<int>*> m;
    int i=0;
    LinkedListNode<int>* ptr = head;
    while (ptr) {
        m[ptr] =new LinkedListNode<int>(ptr->data);
        ptr = ptr->next;
    }
    
    ptr = head;
    while (ptr) {
        m[ptr]->next = m[ptr->next];
        m[ptr]->random = m[ptr->random];
        ptr = ptr->next;
    }
    return m[head];
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
