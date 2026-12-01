//<----------> Iterative Solution <------------------->

#include<vector>
#include <iterator>

using namespace std;

// Node type normally supplied by the online judge.
struct Node {
    int data;
    Node *next;
    Node *back;
    Node() : data(), next(nullptr), back(nullptr) {}
    Node(int x) : data(x), next(nullptr), back(nullptr) {}
    Node(int x, Node *a, Node *b) : data(x), next(a), back(b) {}
};
class Solution
{
    public:
    //Function to reverse a linked list.
    struct Node* reverseList(struct Node *head)
    {
        vector<int> ans;
        
        struct Node* curr;
        
        if(head == NULL) return{};
        for(curr = head; curr!=NULL; curr=curr->next){
            ans.push_back(curr->data);
        }
        
        for(curr = head; curr!=NULL; curr=curr->next){
            curr->data = ans.back();
            ans.pop_back();
        }
        return head;
        
    }
    
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
