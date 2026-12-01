#include <vector>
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
        BinaryTreeNode < T > *left;
        BinaryTreeNode < T > *right;

        BinaryTreeNode(T data) {
            this -> data = data;
            left = NULL;
            right = NULL;
        }
    };

*************************************************************/
void changeTree(BinaryTreeNode < int > * root) {
    // Write your code here.
    if(root==NULL) 
        return;
    int child=0;
    if(root->left) 
        child+=(root->left->data);
    if(root->right) 
        child+=(root->right->data);
    if(child>=root->data) 
        root->data=child;
    else
    {
        if(root->left)
            root->left->data=root->data;
        if(root->right) 
            root->right->data=root->data;
    }
    changeTree(root->left);
    changeTree(root->right);
    
    int tot=0;
    if(root->left) 
        tot+=root->left->data;
    if(root->right) 
        tot+=root->right->data;
    if(root->left or root->right) 
        root->data=tot;
}  

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
