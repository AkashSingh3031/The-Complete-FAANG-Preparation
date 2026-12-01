#include <vector>

using namespace std;

// Node type normally supplied by the online judge.
template <typename T>
struct TreeNode {
    T data;
    int size;
    TreeNode<T> *left;
    TreeNode<T> *right;
    TreeNode() : data(), size(0), left(nullptr), right(nullptr) {}
    TreeNode(T x) : data(x), size(0), left(nullptr), right(nullptr) {}
    TreeNode(T x, TreeNode<T> *a, TreeNode<T> *b) : data(x), size(0), left(a), right(b) {}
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
void solve(TreeNode<int>* root,vector<int> &ans,int level){
    if(root==NULL)
        return;
    
    if(ans.size()==level)
        ans.push_back(root->data);
    
    solve(root->left,ans,level+1);
    solve(root->right,ans,level+1);
}

vector<int> getLeftView(TreeNode<int> *root)
{
    // Write your code here
    vector<int> ans;
    solve(root,ans,0);
    return ans;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
