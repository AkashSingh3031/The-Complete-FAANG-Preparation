// Reverse Linked List
// https://leetcode.com/problems/reverse-linked-list/
// Time: O(n)   Space: O(1)
#include <algorithm>
#include <climits>
#include <cstdio>
#include <functional>
#include <iostream>
#include <numeric>
#include <queue>
#include <sstream>
#include <stack>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>
using namespace std;

// ---- input helpers (driver only) ----
static string readLine() {
    string line;
    getline(cin, line);
    if (!line.empty() && line.back() == '\r') line.pop_back();
    return line;
}

static vector<int> readInts() {
    istringstream in(readLine());
    vector<int> v;
    int x;
    while (in >> x) v.push_back(x);
    return v;
}

struct ListNode {
    int val;
    ListNode *next = nullptr;
    explicit ListNode(int v) : val(v) {}
};

static ListNode *readList() {
    ListNode dummy(0), *tail = &dummy;
    for (int x : readInts()) tail = tail->next = new ListNode(x);
    return dummy.next;
}

// ---- solution ----
ListNode *solve(ListNode *head) {
    ListNode *prev = nullptr;
    while (head) {
        ListNode *next = head->next;
        head->next = prev;
        prev = head;
        head = next;
    }
    return prev;
}

int main() {
    auto a0 = readList();
    auto ans = solve(a0);
    for (ListNode *p = ans; p; p = p->next) cout << p->val << (p->next ? " " : "");
    cout << "\n";
    return 0;
}
