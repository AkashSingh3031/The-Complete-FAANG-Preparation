// Container With Most Water
// https://leetcode.com/problems/container-with-most-water/
// Time: O(n)   Space: O(1)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static long solve(int[] height) {
        int lo = 0, hi = height.length - 1;
        long best = 0;
        while (lo < hi) {
            best = Math.max(best, (long) (hi - lo) * Math.min(height[lo], height[hi]));
            if (height[lo] < height[hi]) lo++; // the shorter line limits the area
            else hi--;
        }
        return best;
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
