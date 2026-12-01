// Invert Binary Tree
// https://leetcode.com/problems/invert-binary-tree/
// Time: O(n)   Space: O(h)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static void invert(TreeNode node) {
        if (node == null) return;
        TreeNode t = node.left;
        node.left = node.right;
        node.right = t;
        invert(node.left);
        invert(node.right);
    }

    static void preorder(TreeNode node, List<Integer> out) {
        if (node == null) return;
        out.add(node.val);
        preorder(node.left, out);
        preorder(node.right, out);
    }

    static int[] solve(TreeNode root) {
        invert(root);
        List<Integer> out = new ArrayList<>();
        preorder(root, out); // traversal only so the result can be printed and tested
        int[] ans = new int[out.size()];
        for (int i = 0; i < ans.length; i++) ans[i] = out.get(i);
        return ans;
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
        int[] ans = solve(a0);
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < ans.length; i++) sb.append(i > 0 ? " " : "").append(ans[i]);
        System.out.println(sb);
    }
}
