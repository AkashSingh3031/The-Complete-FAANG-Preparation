/*************************************************************

    Following is the Binary Tree node structure

    template <typename T>

    class TreeNode{
    public:
        T data;
        TreeNode<T> *left;
        TreeNode<T> *right;

        TreeNode(T data) {
            this->data = data;
            left = NULL;
            right = NULL;
        }
        ~TreeNode() {
            if (left){
                delete left;
            }
            if (right){
                delete right;
            }
        }
    };

*************************************************************/
#include <algorithm>
#include <iterator>
#include <vector>

using namespace std;

// Node type normally supplied by the online judge.
template <typename T>
struct TreeNode {
    T val;
    int size;
    TreeNode<T> *left;
    TreeNode<T> *right;
    TreeNode() : val(), size(0), left(nullptr), right(nullptr) {}
    TreeNode(T x) : val(x), size(0), left(nullptr), right(nullptr) {}
    TreeNode(T x, TreeNode<T> *a, TreeNode<T> *b) : val(x), size(0), left(a), right(b) {}
};
TreeNode<int>* bstFromInorder(int s, int e, vector<int>& inorder) {
    if(s>e)
        return NULL;

    int mid = (s + (e - s) / 2);
    TreeNode<int>* root = new TreeNode<int>(inorder[mid]);
    root->left = bstFromInorder(s, mid-1, inorder);
    root->right = bstFromInorder(mid+1, e, inorder);

    return root;
}

TreeNode<int>* preOrderTree(vector<int> &preorder){
    // Write your code here.
    sort(preorder.begin(), preorder.end());
    return bstFromInorder(0, preorder.size()-1, preorder);
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
