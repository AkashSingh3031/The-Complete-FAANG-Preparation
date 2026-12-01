// Median of Two Sorted Arrays
// https://leetcode.com/problems/median-of-two-sorted-arrays/
// Time: O(log(min(m, n)))   Space: O(1)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static double solve(int[] a, int[] b) {
        if (a.length > b.length) return solve(b, a); // binary search on the shorter array
        int m = a.length, n = b.length, half = (m + n + 1) / 2;
        int lo = 0, hi = m;
        while (lo <= hi) {
            int i = lo + (hi - lo) / 2, j = half - i; // take i from a and j from b
            long aLeft = i > 0 ? a[i - 1] : Long.MIN_VALUE, aRight = i < m ? a[i] : Long.MAX_VALUE;
            long bLeft = j > 0 ? b[j - 1] : Long.MIN_VALUE, bRight = j < n ? b[j] : Long.MAX_VALUE;
            if (aLeft > bRight) hi = i - 1;
            else if (bLeft > aRight) lo = i + 1;
            else {
                long leftMax = Math.max(aLeft, bLeft);
                if ((m + n) % 2 == 1) return (double) leftMax;
                return (leftMax + Math.min(aRight, bRight)) / 2.0;
            }
        }
        return 0.0; // unreachable for valid (sorted, not both empty) input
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
        int[] a1 = readInts(br);
        double ans = solve(a0, a1);
        System.out.println(String.format("%.1f", ans));
    }
}
