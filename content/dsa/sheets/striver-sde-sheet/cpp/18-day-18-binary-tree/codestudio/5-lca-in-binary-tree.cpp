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

bool path(TreeNode<int> *root, vector<int> &arr, int &n){
    if(!root)return false;
    arr.push_back(root->data);
    if(root->data==n)return true;
    if(path(root->left,arr,n)||path(root->right,arr,n))return true;
    arr.pop_back();
    return false;
}
int lowestCommonAncestor(TreeNode<int> *root, int x, int y)
{
    vector<int> arr1,arr2;
    path(root,arr1,x);
    path(root,arr2,y);
    int n=arr1.size();
    int m=arr2.size();
    int i=0,j=0;
    int ans;
    while(i<n && j<m){
        if(arr1[i]==arr2[j]){
            ans=arr1[i];
        }
        i++;
        j++;
    }
    return ans;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
