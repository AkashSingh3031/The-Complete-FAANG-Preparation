#include <vector>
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
        T val;
        TreeNode<T> *left;
        TreeNode<T> *right;

        TreeNode(T val) {
            this->val = val;
            left = NULL;
            right = NULL;
        }
    };

************************************************************/

int floorInBST(TreeNode<int> * root, int X)
{
    // Write your code here.
    int floorVal = 0;
    while(root != NULL) {
        
        if(root -> val == X) {
            floorVal = root -> val;
            return floorVal;
        }
        else if(root -> val > X) {
            root = root -> left;
        }
        else {
            floorVal = root -> val;
            root = root -> right;
        }
    }
    return floorVal;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
