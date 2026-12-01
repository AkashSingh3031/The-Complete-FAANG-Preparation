#include <vector>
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
int ans;
void inorder(TreeNode<int>* root, int& k) {
    if (!root) return;
    inorder(root->left, k);
    if (--k == 0){
        ans = root->data;
        return;
    } 
    inorder(root->right, k);
}
   
int kthSmallest(TreeNode<int> *root, int k)
{
    inorder(root, k);
    return ans;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
