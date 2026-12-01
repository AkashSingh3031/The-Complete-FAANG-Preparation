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

/*   
    template <typename T = int>
	class TreeNode
	{
		public:
		T data;
		TreeNode<T> *left;
		TreeNode<T> *right;

		TreeNode(T data)
		{
			this->data = data;
			left = NULL;
			right = NULL;
		}

		~TreeNode()
		{
			if (left != NULL)
			{
		  		delete left;
			}
			if (right != NULL)
			{
			 	delete right;
			}
		}
	};
*/


void traverse(TreeNode<int>* node, int x, vector<int>& order){
    if(!node) return;
    
    order.push_back(node->data);

    if(node->data == x) return;

    traverse(node->left, x, order);
    traverse(node->right, x, order);

    if(order[order.size()-1] != x)
        order.pop_back();
}

vector<int> pathInATree(TreeNode<int> *root, int x)
{
    vector<int> order;
    traverse(root, x, order);
    return order;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
