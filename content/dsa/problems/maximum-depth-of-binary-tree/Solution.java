// Maximum Depth of Binary Tree
// https://leetcode.com/problems/maximum-depth-of-binary-tree/
// Time: O(n)   Space: O(h)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static int solve(TreeNode root) {
        if (root == null) return 0;
        return 1 + Math.max(solve(root.left), solve(root.right));
    }

    // ---- input helpers (driver only) ----
    static String[] readStrs(BufferedReader br) throws IOException {
        String line = br.readLine();
        if (line == null || line.trim().isEmpty()) return new String[0];
        return line.trim().split("\\s+");
    }

    static class TreeNode {
        int val;
        TreeNode left, right;

        TreeNode(int val) { this.val = val; }
    }

    // Builds a tree from a level-order line such as "3 9 20 null null 15 7".
    static TreeNode readTree(BufferedReader br) throws IOException {
        String[] t = readStrs(br);
        if (t.length == 0 || t[0].equals("null")) return null;
        TreeNode root = new TreeNode(Integer.parseInt(t[0]));
        Deque<TreeNode> q = new ArrayDeque<>();
        q.add(root);
        int i = 1;
        while (!q.isEmpty() && i < t.length) {
            TreeNode cur = q.poll();
            if (i < t.length && !t[i].equals("null")) { cur.left = new TreeNode(Integer.parseInt(t[i])); q.add(cur.left); }
            i++;
            if (i < t.length && !t[i].equals("null")) { cur.right = new TreeNode(Integer.parseInt(t[i])); q.add(cur.right); }
            i++;
        }
        return root;
    }

    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        TreeNode a0 = readTree(br);
        int ans = solve(a0);
        System.out.println(ans);
    }
}
