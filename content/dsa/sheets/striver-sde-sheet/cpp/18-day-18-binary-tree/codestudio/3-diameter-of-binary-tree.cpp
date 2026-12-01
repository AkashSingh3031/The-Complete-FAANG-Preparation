#include <vector>
#include <algorithm>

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

int solve(TreeNode<int> *root,int &dia){
    if(!root)return -1;
    int left=1+solve(root->left,dia);
    int right=1+solve(root->right,dia);
    dia=max(dia,left+right);
    return max(left,right);
}

int diameterOfBinaryTree(TreeNode<int> *root)
{
    int dia=0;
    solve(root,dia);
    return dia;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
