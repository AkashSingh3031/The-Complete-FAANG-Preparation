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

/**
 * Definition for singly-linked list.
 * struct ListNode {
 *     int val;
 *     ListNode *next;
 *     ListNode() : val(0), next(nullptr) {}
 *     ListNode(int x) : val(x), next(nullptr) {}
 *     ListNode(int x, ListNode *next) : val(x), next(next) {}
 * };
 */
class Solution {
public:
    ListNode* addTwoNumbers(ListNode* l1, ListNode* l2) {
        if (l1 == NULL and l2 == NULL) 
            return NULL;
		else if (l1 == NULL) 
            return l2; 
		else if (l2 == NULL) 
            return l1; 

		int add = l1->val + l2->val;
		ListNode *res = new ListNode(add % 10);
		res->next = addTwoNumbers(l1->next, l2->next);
        
		if (add >= 10) 
            res->next = addTwoNumbers(res->next, new ListNode(1));
        return res;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
