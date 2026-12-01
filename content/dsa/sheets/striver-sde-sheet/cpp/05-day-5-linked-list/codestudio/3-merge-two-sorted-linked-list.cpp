#include <vector>
#include <algorithm>
#include <iterator>

using namespace std;

// Node type normally supplied by the online judge.
template <typename T>
struct Node {
    T data;
    Node<T> *next;
    Node() : data(), next(nullptr) {}
    Node(T x) : data(x), next(nullptr) {}
    Node(T x, Node<T> *a) : data(x), next(a) {}
};
/************************************************************

    Following is the linked list node structure.
    
    template <typename T>
    class Node {
        public:
        T data;
        Node* next;

        Node(T data) {
            next = NULL;
            this->data = data;
        }

        ~Node() {
            if (next != NULL) {
                delete next;
            }
        }
    };

************************************************************/

Node<int>* sortTwoLists(Node<int>* first, Node<int>* second)
{
    // Write your code here.
    if(first == NULL)
        return second;
    if(second == NULL)
        return first;
    if(first->data > second->data)
        swap(first, second);
    
    Node<int> *res = first;
    while(first != NULL and second != NULL) {
        Node<int> *temp = first;
        while(first != NULL and first->data <= second->data) {
            temp = first;
            first = first->next;
        }
        temp->next = second;
        swap(first, second);
    }
    return res;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
