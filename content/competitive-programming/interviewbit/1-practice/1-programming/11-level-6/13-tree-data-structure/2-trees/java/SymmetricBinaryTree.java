public class SymmetricBinaryTree {
    public int isSymmetric(TreeNode root) {
 if(root==null){return 1;}
 if(check(root.left,root.right)==true)
 return 1;
 else
 return 0;
 
}
public boolean check(TreeNode Lst,TreeNode Rst){
    if(Lst==null&&Rst==null)
        return true;
    else if(Lst==null||Rst==null)
        return false;
    if(Rst.val!=Lst.val)
        return false;
    return check(Lst.left,Rst.right)&&check(Lst.right,Rst.left);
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
