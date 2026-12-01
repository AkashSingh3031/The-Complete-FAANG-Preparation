#include <algorithm>
#include <iterator>
#include <vector>

using namespace std;

// Node type normally supplied by the online judge.
struct ListNode {
    int val;
    int size;
    ListNode *next;
    ListNode() : val(), size(0), next(nullptr) {}
    ListNode(int x) : val(x), size(0), next(nullptr) {}
    ListNode(int x, ListNode *a) : val(x), size(0), next(a) {}
};

class Solution {
public:
    ListNode* sortList(ListNode* head) {
        if(head == NULL) 
             return NULL;
        else if(head->next == NULL)
             return head;
        else{
            vector<int> v;
            ListNode *result = head;
            while(result != NULL){
                v.push_back(result->val);
                result = result->next;
            } 
            sort(v.begin(),v.end());
            result = head;
            for(int i=0;i<v.size();i++){
                result->val = v.at(i);
                result = result->next;
            } 
            return head;            
        }
    }
};

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
