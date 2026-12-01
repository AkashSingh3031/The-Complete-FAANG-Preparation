public class MaxDepthOfBT {
    public int findheight(TreeNode root){
        if(root==null){return 0;}
        return 1+Math.max(findheight(root.left),findheight(root.right));
    }
    public int maxDepth(TreeNode A) {
        int t=findheight(A);
        return t;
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
