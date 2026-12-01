// Merge Two Sorted Lists
// https://leetcode.com/problems/merge-two-sorted-lists/
// Time: O(n + m)   Space: O(1)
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
ListNode *solve(ListNode *a, ListNode *b) {
    ListNode dummy(0), *tail = &dummy;
    while (a && b) {
        if (a->val <= b->val) { tail->next = a; a = a->next; }
        else { tail->next = b; b = b->next; }
        tail = tail->next;
    }
    tail->next = a ? a : b;
    return dummy.next;
}

int main() {
    auto a0 = readList();
    auto a1 = readList();
    auto ans = solve(a0, a1);
    for (ListNode *p = ans; p; p = p->next) cout << p->val << (p->next ? " " : "");
    cout << "\n";
    return 0;
}
