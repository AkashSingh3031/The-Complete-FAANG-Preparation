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
   
   class TreeNode<T>
   { 
   public:
        T data; 
        TreeNode<T> *left;
        TreeNode<T> *right;
   
        TreeNode(T data) 
  		{ 
            this -> data = data; 
            left = NULL; 
            right = NULL; 
        }
   };
   
   
 ************************************************************/
TreeNode<int> *Tree(vector<int>& in, int x, int y,vector<int>& po,int a,int b){
    if(x > y || a > b)
        return nullptr;
    TreeNode<int> *node = new TreeNode<int>(po[b]);
    int SI = x;  
    while(node->data != in[SI])SI++;
    node->left  = Tree(in,x,SI-1,po,a,a+SI-x-1);
    node->right = Tree(in,SI+1,y,po,a+SI-x,b-1);
    return node;
}

TreeNode<int>* getTreeFromPostorderAndInorder(vector<int>& postOrder, vector<int>& inOrder) 
{
	// Write your code here.
    return Tree(inOrder,0,inOrder.size()-1,postOrder,0,postOrder.size()-1);
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
