/*************************************************************

    Following is the Binary Tree node structure

    class BinaryTreeNode
    {
    public :
        T data;
        BinaryTreeNode<T> *left;
        BinaryTreeNode<T> *right;

        BinaryTreeNode(T data) {
            this -> data = data;
            left = NULL;
            right = NULL;
        }
    };

*************************************************************/

#include <queue>
#include <vector>

using namespace std;

// Node type normally supplied by the online judge.
template <typename T>
struct BinaryTreeNode {
    T data;
    int size;
    BinaryTreeNode<T> *left;
    BinaryTreeNode<T> *right;
    BinaryTreeNode() : data(), size(0), left(nullptr), right(nullptr) {}
    BinaryTreeNode(T x) : data(x), size(0), left(nullptr), right(nullptr) {}
    BinaryTreeNode(T x, BinaryTreeNode<T> *a, BinaryTreeNode<T> *b) : data(x), size(0), left(a), right(b) {}
};
vector<int> zigZagTraversal(BinaryTreeNode<int> *root)
{
    vector<int> ans;
    if(root == NULL) return ans;
    queue<BinaryTreeNode<int> *> q;
        q.push(root);
        
        bool leftToRight=true;
        
        while(!q.empty()) {
            int size=q.size();
            vector<int> row(size);
            
            for(int i=0; i<size; i++) {
                BinaryTreeNode<int> * node=q.front();
                q.pop();
                
                int index=leftToRight?i:(size-1-i);
                
                row[index]=node->data;
                if(node->left != NULL) 
                    q.push(node->left);
                if(node->right != NULL)
                    q.push(node->right);
            }
            leftToRight = !leftToRight;
            for(int i=0; i<row.size(); i++) {
                ans.push_back(row[i]);
            }
        }
        return ans;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
