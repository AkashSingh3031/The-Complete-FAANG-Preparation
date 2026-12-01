// Top K Frequent Elements
// https://leetcode.com/problems/top-k-frequent-elements/
// Time: O(n)   Space: O(n)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static int[] solve(int[] nums, int k) {
        Map<Integer, Integer> count = new HashMap<>();
        for (int x : nums) count.merge(x, 1, Integer::sum);
        List<List<Integer>> bucket = new ArrayList<>(); // bucket.get(c) = values that occur c times
        for (int i = 0; i <= nums.length; i++) bucket.add(new ArrayList<>());
        for (Map.Entry<Integer, Integer> e : count.entrySet()) bucket.get(e.getValue()).add(e.getKey());
        List<Integer> picked = new ArrayList<>();
        for (int c = nums.length; c >= 1 && picked.size() < k; c--)
            for (int v : bucket.get(c))
                if (picked.size() < k) picked.add(v);
        Collections.sort(picked); // canonical order for testing
        int[] ans = new int[picked.size()];
        for (int i = 0; i < ans.length; i++) ans[i] = picked.get(i);
        return ans;
    }

    // ---- input helpers (driver only) ----
    static int[] readInts(BufferedReader br) throws IOException {
        String line = br.readLine();
        if (line == null || line.trim().isEmpty()) return new int[0];
        String[] parts = line.trim().split("\\s+");
        int[] a = new int[parts.length];
        for (int i = 0; i < parts.length; i++) a[i] = Integer.parseInt(parts[i]);
        return a;
    }

    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        int[] a0 = readInts(br);
        int a1 = Integer.parseInt(br.readLine().trim());
        int[] ans = solve(a0, a1);
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < ans.length; i++) sb.append(i > 0 ? " " : "").append(ans[i]);
        System.out.println(sb);
    }
}
