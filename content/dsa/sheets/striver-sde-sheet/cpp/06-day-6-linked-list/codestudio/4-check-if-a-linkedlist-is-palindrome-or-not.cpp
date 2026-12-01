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

LinkedListNode<int>* temp;
bool check(LinkedListNode<int>* p) {
    if (NULL == p) 
        return true;
    bool isPal = check(p->next) & (temp->data == p->data);
    temp = temp->next;
    return isPal;
}

bool isPalindrome(LinkedListNode<int> *head) {
    // Write your code here.
    temp = head;
    return check(head);
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
