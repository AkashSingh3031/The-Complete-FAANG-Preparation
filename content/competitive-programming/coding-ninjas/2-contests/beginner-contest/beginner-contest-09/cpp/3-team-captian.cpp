#include <iterator>

using namespace std;

// Linked-list node normally supplied by the online judge.
class List {
  public:
    int data;
    List *next;
    List() : data(0), next(nullptr) {}
    List(int v) : data(v), next(nullptr) {}
};

/************************************************
   
   Following is the linkedList class structure:

   class List {
    public:
        int data;
        List *next;
        List() {};
        List(int v){
            data = v;
            next = NULL;
        };
   };

*************************************************/

/*
    Time Complexity : O( N )
    Space Complexity : O( 1 )
    
    where 'N' are the number of nodes in LinkedList.
*/

int findCaptian(List *head) {

   // If 'HEAD->NEXT' is 'NULL' return 'HEAD->DATA'.
   if(!head->next) {
      return head->data;
   }

   // Creating two pointer 'SLOW' and 'FAST' pointer.
   List *slow = head , *fast = head->next;

   // Iterating over 'FAST' twice than 'SLOW'.
   while(fast != NULL) {
      fast = fast->next->next;
      slow = slow->next;
   }

   // Return 'SLOW->DATA'.
   return slow->data;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
