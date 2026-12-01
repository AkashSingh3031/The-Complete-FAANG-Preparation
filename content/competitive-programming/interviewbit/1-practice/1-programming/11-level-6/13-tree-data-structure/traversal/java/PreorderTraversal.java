import java.util.*;

public class PreorderTraversal {
    public ArrayList<Integer> preorderTraversal(TreeNode A) {
 		ArrayList<Integer> ans = new ArrayList<>();
    	Stack<TreeNode> stack = new Stack<>();

    	if (A == null) {
    		return ans;
    	}
    	stack.push(A);

    	while (!stack.isEmpty()) {
    		TreeNode temp = stack.pop();
    		ans.add(temp.val);

    		if (temp.right != null) {
    			stack.push(temp.right);
    		}
    		if (temp.left != null) {
    			stack.push(temp.left);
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
