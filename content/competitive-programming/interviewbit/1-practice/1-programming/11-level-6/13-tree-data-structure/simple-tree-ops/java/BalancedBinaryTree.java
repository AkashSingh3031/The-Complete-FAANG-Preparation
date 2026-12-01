public class BalancedBinaryTree {
    public int isBalanced(TreeNode root) {
             if(checkheight(root)==false)
             return 0;
            return 1;
    }
     public  boolean checkheight(TreeNode root){
        if(root==null){return true;}
        int lh=calcheight(root.left);
        int rh=calcheight(root.right);
        if(Math.abs(lh-rh)<=1&&checkheight(root.left)&&checkheight(root.right)){
            return true;
        }
       return false;
        
    }
    public  int calcheight(TreeNode root){
        if(root==null){return 0;}
        return (1+Math.max(calcheight(root.left),calcheight(root.right)));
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
