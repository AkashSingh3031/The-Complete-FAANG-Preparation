// House Robber
// https://leetcode.com/problems/house-robber/
// Time: O(n)   Space: O(1)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static long solve(int[] nums) {
        long twoBack = 0, oneBack = 0; // best up to i-2, best up to i-1
        for (int x : nums) {
            long cur = Math.max(oneBack, twoBack + x);
            twoBack = oneBack;
            oneBack = cur;
        }
        return oneBack;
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
        long ans = solve(a0);
        System.out.println(ans);
    }
}
