/************************************************************
    Following is the Binary Search Tree node structure
    
    template <typename T>
    class TreeNode {
        public :
        T data;
        TreeNode<T> *left;
        TreeNode<T> *right;

        TreeNode(T data) {
            this -> data = data;
            left = NULL;
            right = NULL;
        }

        ~TreeNode() {
            if(left)
                delete left;
            if(right)
                delete right;
        }
    };

************************************************************/

#include <vector>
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
int KthLargestNumber(TreeNode<int>* root, int k) 
{
    // Write your code here.
    stack<TreeNode<int>*>st;
    int cnt=0;
    while(true){
        if(root){
            st.push(root);
            root=root->right;
        }
        else{
            if(st.empty()) break;
            root=st.top();
            st.pop();
            cnt++;
            if(cnt==k)
                return root->data;
            root=root->left;
        }
    }
    return -1;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
