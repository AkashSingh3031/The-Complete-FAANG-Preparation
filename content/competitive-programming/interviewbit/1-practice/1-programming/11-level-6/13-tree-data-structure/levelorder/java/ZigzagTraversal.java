import java.util.*;

public class ZigzagTraversal {
    public ArrayList<ArrayList<Integer>> zigzagLevelOrder(TreeNode root) {
        ArrayList<ArrayList<Integer>> alist=new ArrayList<ArrayList<Integer>>();
        
        Queue<TreeNode> q=new LinkedList<>();
        q.add(root);
        int y=0;
        while(q.size()>0)
        {
            ArrayList<Integer> a=new ArrayList<Integer>();
            int k=q.size();
            TreeNode x=null;
            for(int j=0;j<k;j++)
            {
                x=q.peek();
                q.remove();
               a.add(x.val);
                //System.out.print(x.data+" ");
                if(x.left!=null)
                q.add(x.left);
                if(x.right!=null)
                q.add(x.right);
            }
            if(y%2==0)
            alist.add(a);
            else{
                Collections.reverse(a);
                alist.add(a);
            }
            y++;
            //System.out.println();
        }
        return alist;
        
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
