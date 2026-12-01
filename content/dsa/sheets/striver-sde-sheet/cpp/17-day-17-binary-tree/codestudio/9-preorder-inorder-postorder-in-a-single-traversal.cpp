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

/************************************************************

    Following is the Binary Tree node structure:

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


************************************************************/

void inorder(BinaryTreeNode<int> *root,vector<int>&in)
{
    if(root==NULL)
        return;
    inorder(root->left,in);
    in.push_back(root->data);
    inorder(root->right,in);
    return;
}
void preorder(BinaryTreeNode<int> *root,vector<int>&pre)
{
    if(root==NULL)
        return;
    pre.push_back(root->data);
    preorder(root->left,pre);
    preorder(root->right,pre);
    return;
}
void postorder(BinaryTreeNode<int> *root,vector<int>&post)
{
    if(root==NULL)
        return;
    postorder(root->left,post);
    postorder(root->right,post);
    post.push_back(root->data);
    return;
}

vector<vector<int>> getTreeTraversal(BinaryTreeNode<int> *root){
    vector<vector<int>> arr;
    vector<int>in;
    vector<int>pre;
    vector<int>post;
    inorder(root,in);
    preorder(root,pre);
    postorder(root,post);
    arr.push_back(in);
    arr.push_back(pre);
    arr.push_back(post);
    return arr;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
