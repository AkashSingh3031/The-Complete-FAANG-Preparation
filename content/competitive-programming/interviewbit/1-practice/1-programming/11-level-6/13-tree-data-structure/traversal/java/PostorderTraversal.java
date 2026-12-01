import java.util.*;

public class PostorderTraversal {
    public ArrayList<Integer> postorderTraversal(TreeNode A) {
         ArrayList<Integer> ans= new ArrayList<>();
        Stack<TreeNode> stack = new Stack<>();
       
        if (A == null) return ans;
        while (A != null || !stack.isEmpty()) {
            if (A != null) {
                stack.push(A);
                A = A.left;
            }
            else {
                TreeNode temp = stack.peek().right;
                if (temp == null) {
                    temp = stack.pop();
                    ans.add(temp.val);
                    while(!stack.isEmpty() && temp == stack.peek().right) {
                        temp = stack.pop();
                        ans.add(temp.val);
                    }
                }
                else {
                    A = temp;
                }
        }
        
        
    }
    return ans;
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
