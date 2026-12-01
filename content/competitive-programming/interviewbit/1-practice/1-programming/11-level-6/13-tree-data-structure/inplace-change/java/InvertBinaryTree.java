public class InvertBinaryTree {
    public TreeNode invertTree(TreeNode root) {
                if(root==null){return root;}
        invert(root);
        return root;
    }
    public void invert(TreeNode root){
        if(root.left==null&&root.right==null){
            return ;
        }
        TreeNode temp=root.right;
        root.right=root.left;
        root.left=temp;
        if(root.left!=null)
        invert(root.left);
        if(root.right!=null)
        invert(root.right);
    }
}

// Node type normally supplied by the online judge.
class TreeNode {
    int val;
    TreeNode left;
    TreeNode right;

    TreeNode() {}

    TreeNode(int val) { this.val = val; }

    TreeNode(int val, TreeNode left, TreeNode right) {
        this.val = val;
        this.left = left;
        this.right = right;
    }
}
