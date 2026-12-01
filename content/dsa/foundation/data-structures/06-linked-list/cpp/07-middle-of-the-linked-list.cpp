#include <vector>
#include <iterator>

using namespace std;

// Node type normally supplied by the online judge.
struct ListNode {
    int val;
    ListNode *next;
    ListNode() : val(), next(nullptr) {}
    ListNode(int x) : val(x), next(nullptr) {}
    ListNode(int x, ListNode *a) : val(x), next(a) {}
};

 ListNode* middleNode(ListNode* head) {
        
       if(head == NULL) return NULL;
        
       ListNode *slow = head;
       ListNode *fast = head;
        
       while(fast != NULL && fast->next != NULL){
           
           slow = slow -> next;
           fast = fast -> next -> next;
           
       } 
        
      return slow; 
        
    }

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
