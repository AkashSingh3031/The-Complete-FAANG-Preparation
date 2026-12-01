#include <vector>
#include <algorithm>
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
    ListNode* mergeTwoLists(ListNode* l1, ListNode* l2) {
        if(l1 == NULL) 
            return l2;
        if(l2 == NULL) 
            return l1;
        if(l1->val > l2->val) 
            swap(l1,l2);

        ListNode* res = l1;
        while(l1 != NULL && l2 != NULL) {
            ListNode* temp = NULL;
            while(l1 != NULL && l1->val <= l2->val) {
                temp = l1; 
                l1 = l1->next;
            }
            temp->next = l2;
            swap(l1,l2);
        }
        return res;
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
