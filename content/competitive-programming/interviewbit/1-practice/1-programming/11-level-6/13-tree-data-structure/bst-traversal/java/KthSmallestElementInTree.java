import java.util.*;

public class KthSmallestElementInTree {
    List<Integer> al=new ArrayList<Integer>();
    public int kthsmallest(TreeNode root, int k) {
        inorder(root);
        return al.get(k-1);
    }
    public void inorder(TreeNode root){
        if(root==null){return ;}
        inorder(root.left);
        al.add(root.val);
        inorder(root.right);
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
