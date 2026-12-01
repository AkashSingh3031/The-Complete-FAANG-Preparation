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
TreeNode<int>* build(vector<int>& preorder, vector<int>& inorder, int& rootIdx, int left, int right) {
    if (left > right) return NULL;
    int pivot = left;
    while(inorder[pivot] != preorder[rootIdx]) pivot++;

    rootIdx++;
    TreeNode<int>* newNode = new TreeNode<int>(inorder[pivot]);
    newNode->left = build(preorder, inorder, rootIdx, left, pivot-1);
    newNode->right = build(preorder, inorder, rootIdx, pivot+1, right);
    return newNode;
}

TreeNode<int> *buildBinaryTree(vector<int> &inorder, vector<int> &preorder)
{
    int rootIdx = 0;
    return build(preorder, inorder, rootIdx, 0, inorder.size()-1);
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
