/************************************************************

    Following is the TreeNode class structure

    template <typename T>
    class TreeNode {
       public:
        T data;
        TreeNode<T> *left;
        TreeNode<T> *right;

        TreeNode(T data) {
            this->data = data;
            left = NULL;
            right = NULL;
        }
    };

************************************************************/

#include <vector>
#include <iterator>
#include <stack>

using namespace std;

// Node type normally supplied by the online judge.
template <typename T>
struct TreeNode {
    T data;
    TreeNode<T> *left;
    TreeNode<T> *right;
    TreeNode() : data(), left(nullptr), right(nullptr) {}
    TreeNode(T x) : data(x), left(nullptr), right(nullptr) {}
    TreeNode(T x, TreeNode<T> *a, TreeNode<T> *b) : data(x), left(a), right(b) {}
};
class BSTiterator
{
    public:
    stack<TreeNode<int>*> order;
    BSTiterator(TreeNode<int>*root)
    {
        // write your code here
        inorder(root);
    }
    
    void inorder(TreeNode<int>* root){
        while(root != NULL){
            order.push(root);
            root = root->left;
        }    
    }

    int next()
    {
        // write your code here
        TreeNode<int>* topi = order.top();
        order.pop();
        inorder(topi->right);
        return topi->data;
    }

    bool hasNext()
    {
        // write your code here
        return !order.empty();
    }
};


/*
    Your BSTIterator object will be instantiated and called as such:
    BSTIterator iterator(root);
    while(iterator.hasNext())
    {
       print(iterator.next());
    }
*/

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
