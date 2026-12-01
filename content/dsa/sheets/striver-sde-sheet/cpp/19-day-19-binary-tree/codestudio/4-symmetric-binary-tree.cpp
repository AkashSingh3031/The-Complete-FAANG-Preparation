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

/*****************************************************

    Following is the Binary Tree node structure:
    
    class BinaryTreeNode {
        public : 
        T data;
        BinaryTreeNode<T> *left;
        BinaryTreeNode<T> *right;

        BinaryTreeNode(T data) {
            this -> data = data;
            left = NULL;
            right = NULL;
        }
        
        ~BinaryTreeNode() {
            if(left) 
                delete left;
            if(right) 
                delete right;
        }
    };

******************************************************/


bool isIdentical(BinaryTreeNode<int>* root1, BinaryTreeNode<int>* root2) {
    if(root1 == NULL || root2 == NULL) return root1==root2;
    return ((root1->data == root2->data) && isIdentical(root1->left, root2->right) && isIdentical(root1->right, root2->left));
}

bool isSymmetric(BinaryTreeNode<int>* root)
{
    if(!root) return true;
    return isIdentical(root->left, root->right);
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
