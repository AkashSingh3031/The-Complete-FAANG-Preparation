/************************************************************

    Following is the TreeNode class structure:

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
#include <algorithm>
#include <map>
#include <queue>
#include <utility>
#include <vector>
using namespace std;

// Node type normally supplied by the online judge.
template <typename T>
struct TreeNode {
    T val;
    int count;
    TreeNode<T> *left;
    TreeNode<T> *right;
    TreeNode() : val(), count(0), left(nullptr), right(nullptr) {}
    TreeNode(T x) : val(x), count(0), left(nullptr), right(nullptr) {}
    TreeNode(T x, TreeNode<T> *a, TreeNode<T> *b) : val(x), count(0), left(a), right(b) {}
};

vector<int> getTopView(TreeNode<int> *root) {
    // Write your code here.
    vector<int>ans;
    if(root==NULL)
        return ans;
    
    queue<pair<TreeNode<int>*,int>>q;
    q.push({root,0});
    map<int,int>mp;
    
    while(!q.empty())
    {
        TreeNode<int>*temp=q.front().first;
        int dist=q.front().second;
        q.pop();
        
        if(mp.count(dist)==0)
            mp[dist]=temp->val;        
        if(temp->left!=NULL)
            q.push({temp->left,dist-1});
        if(temp->right!=NULL)
            q.push({temp->right,dist+1});
    }
    
    for(auto i:mp)
    {
        ans.push_back(i.second);
    }
    return ans;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
