#include <iterator>

using namespace std;

class Node{
 public:
   int data;
   Node* next;
   Node(int data){
       this->data=data;
       this->next=NULL;
   }
};

class Queue {
public:
    Node *head,*tail;
    Queue() {
        head = NULL;
        tail = NULL;
    }

    bool isEmpty() {
        return (head==NULL&&tail==NULL);
    }

    void enqueue(int data) {
        Node *newNode = new Node(data);
        if(head==NULL)
        {
            head = newNode;
            tail = newNode;
        }
        else
        {
            tail->next = newNode;
            tail = newNode;
        }
    }

    int dequeue() {
        if(head==NULL)
            return -1;
        Node*temp=head;
        head = head->next;
        if(head==NULL)
            tail = NULL;
        int x = temp->data;
        delete(temp);
        return x;
    }

    int front() {
        if(head==NULL)
            return -1;
        return (head->data);
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
