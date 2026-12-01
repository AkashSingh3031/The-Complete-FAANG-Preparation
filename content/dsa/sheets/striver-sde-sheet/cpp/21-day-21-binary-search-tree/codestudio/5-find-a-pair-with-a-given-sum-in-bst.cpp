/**********************************************************

    Following is the Binary Tree Node structure:

    template <typename T>
    class BinaryTreeNode {
        public: 
        T data;
        BinaryTreeNode<T> *left;
        BinaryTreeNode<T> *right;

        BinaryTreeNode(T data) {
            this->data = data;
            left = NULL;
            right = NULL;
        }

        ~BinaryTreeNode() {
            if (left)
                delete left;
            if (right)
                delete right;
        }
    };
***********************************************************/
#include <vector>
#include <algorithm>
#include <set>
#include <unordered_set>

using namespace std;

// Node type normally supplied by the online judge.
template <typename T>
struct BinaryTreeNode {
    T data;
    int count;
    BinaryTreeNode<T> *left;
    BinaryTreeNode<T> *right;
    BinaryTreeNode() : data(), count(0), left(nullptr), right(nullptr) {}
    BinaryTreeNode(T x) : data(x), count(0), left(nullptr), right(nullptr) {}
    BinaryTreeNode(T x, BinaryTreeNode<T> *a, BinaryTreeNode<T> *b) : data(x), count(0), left(a), right(b) {}
};

bool dfs(BinaryTreeNode<int>* root, unordered_set<int>& set, int k){
    if(root == NULL)return false;
    if(set.count(k - root->data))return true;
    set.insert(root->data);
    return dfs(root->left, set, k) || dfs(root->right, set, k);
}
bool pairSumBst(BinaryTreeNode<int> *root, int k){
    // Write your code here
    unordered_set<int> set;
    return dfs(root, set, k);
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
