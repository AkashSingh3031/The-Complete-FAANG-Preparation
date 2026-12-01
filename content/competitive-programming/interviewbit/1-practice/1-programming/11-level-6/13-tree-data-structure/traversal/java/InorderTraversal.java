import java.util.*;

public class InorderTraversal {
    public ArrayList<Integer> inorderTraversal(TreeNode A) {
  ArrayList<Integer> arr = new ArrayList<>();
          Stack<TreeNode> stack = new Stack<>();
         
          if (A == null) return arr;
          
          while (true) {
              if (A != null) {
                  stack.push(A);
                  A = A.left;
              }
              else {
                  if (stack.isEmpty()) {
                      break;
                  }
                  A = stack.pop();
                  arr.add(A.val);
                  A = A.right;
              }
          }
          
          return arr;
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
