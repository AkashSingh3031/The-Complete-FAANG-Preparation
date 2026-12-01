#include <vector>
#include <algorithm>
#include <cmath>

using namespace std;

// Node type normally supplied by the online judge.
template <typename T>
struct BinaryTreeNode {
    T data;
    BinaryTreeNode<T> *left;
    BinaryTreeNode<T> *right;
    BinaryTreeNode() : data(), left(nullptr), right(nullptr) {}
    BinaryTreeNode(T x) : data(x), left(nullptr), right(nullptr) {}
    BinaryTreeNode(T x, BinaryTreeNode<T> *a, BinaryTreeNode<T> *b) : data(x), left(a), right(b) {}
};

/*************************************************************
 
    Following is the Binary Tree node structure

    class BinaryTreeNode 
    {
    public : 
        T data;
        BinaryTreeNode<T> *left;
        BinaryTreeNode<T> *right;

        BinaryTreeNode(T data) {
            this -> data = data;
            left = NULL;
            right = NULL;
        }
    };

*************************************************************/
bool ans;
int checkBalance(BinaryTreeNode<int>* root){
    if(!root)
        return 0;
    if(!ans)
        return 0;
    int leftSubTree = checkBalance(root->left);
    int rightSubTree = checkBalance(root->right);
    if(abs(leftSubTree-rightSubTree) > 1){
        ans = false;
    }
    return 1 + max(leftSubTree, rightSubTree);
}

bool isBalancedBT(BinaryTreeNode<int>* root) {
    ans = true;
    int temp = checkBalance(root);
    return ans;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
