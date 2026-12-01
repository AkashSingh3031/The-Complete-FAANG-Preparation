/*
    ----------------- Binary Tree node class for reference -----------------

    template <typename T>
    class BinaryTreeNode {
        public : 
            T data;
            BinaryTreeNode<T> *left;
            BinaryTreeNode<T> *right;
            BinaryTreeNode<T> *next;

            BinaryTreeNode(T data) {
                this -> data = data;
                left = NULL;
                right = NULL;
                next = NULL;
            }
    };
*/
#include <vector>
#include <iterator>
#include <queue>

using namespace std;

// Node type normally supplied by the online judge.
template <typename T>
struct BinaryTreeNode {
    T data;
    int size;
    BinaryTreeNode<T> *next;
    BinaryTreeNode<T> *left;
    BinaryTreeNode<T> *right;
    BinaryTreeNode() : data(), size(0), next(nullptr), left(nullptr), right(nullptr) {}
    BinaryTreeNode(T x) : data(x), size(0), next(nullptr), left(nullptr), right(nullptr) {}
    BinaryTreeNode(T x, BinaryTreeNode<T> *a, BinaryTreeNode<T> *b) : data(x), size(0), next(a), left(b), right(nullptr) {}
};

void connectNodes(BinaryTreeNode< int > *root) {
    // Write your code here.
    if(root==NULL)
        return;
    queue<BinaryTreeNode<int> *>q;
    q.push(root);
    
    while(!q.empty())
    {
        int n=q.size();
        for(int i=0;i<n;i++)
        {
            BinaryTreeNode<int> *temp=q.front();
            q.pop();
            
            if(i==n-1)
                temp->next=NULL;
            else
                temp->next=q.front();
            
            if(temp->left!=NULL)
                q.push(temp->left);
            if(temp->right!=NULL)
                q.push(temp->right);
        }
    }
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
