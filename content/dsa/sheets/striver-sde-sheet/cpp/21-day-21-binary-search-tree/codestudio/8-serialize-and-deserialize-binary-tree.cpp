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
#include <vector>
#include <sstream>
#include <string>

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
void serialize(TreeNode<int>* root, ostringstream& out) {
    if (root) {
        out << root->data << ' ';
        serialize(root->left, out);
        serialize(root->right, out);
    } else {
        out << "# ";
    }
}

TreeNode<int>* deserialize(istringstream& in) {
    string val;
    in >> val;
    if (val == "#")
        return nullptr;
    TreeNode<int>* root = new TreeNode<int>(stoi(val));
    root->left = deserialize(in);
    root->right = deserialize(in);
    return root;
}

string serializeTree(TreeNode<int> *root)
{
    //    Write your code here for serializing the tree
    ostringstream out;
    serialize(root, out);
    return out.str();
}

TreeNode<int>* deserializeTree(string &serialized)
{
    //    Write your code here for deserializing the tree
    istringstream in(serialized);
    return deserialize(in);
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
