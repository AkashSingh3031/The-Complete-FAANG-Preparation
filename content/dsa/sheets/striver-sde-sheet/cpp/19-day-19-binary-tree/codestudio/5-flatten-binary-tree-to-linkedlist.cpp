/************************************************************

    Following is the TreeNode class structure.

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
#include <stack>

using namespace std;

// Node type normally supplied by the online judge.
template <typename T>
struct TreeNode {
    T val;
    TreeNode<T> *left;
    TreeNode<T> *right;
    TreeNode() : val(), left(nullptr), right(nullptr) {}
    TreeNode(T x) : val(x), left(nullptr), right(nullptr) {}
    TreeNode(T x, TreeNode<T> *a, TreeNode<T> *b) : val(x), left(a), right(b) {}
};
TreeNode<int> *flattenBinaryTree(TreeNode<int> *root)
{
    if(!root)return root;
    stack<TreeNode<int> *> st;
    st.push(root);
    TreeNode<int> * cur=root;
    TreeNode<int>* r=cur;
    while(!st.empty()){
        cur=st.top();
        st.pop();
        if(cur->right)st.push(cur->right);
        if(cur->left)st.push(cur->left);
        if(!st.empty())cur->right=st.top();
        cur->left=NULL;
    }
    return r;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
