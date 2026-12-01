// Longest Increasing Subsequence
// https://leetcode.com/problems/longest-increasing-subsequence/
// Time: O(n log n)   Space: O(n)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static int solve(int[] nums) {
        int[] tails = new int[nums.length]; // tails[k] = smallest tail of an increasing subsequence of length k+1
        int size = 0;
        for (int x : nums) {
            int lo = 0, hi = size; // first index with tails[index] >= x
            while (lo < hi) {
                int mid = lo + (hi - lo) / 2;
                if (tails[mid] < x) lo = mid + 1;
                else hi = mid;
            }
            tails[lo] = x;
            if (lo == size) size++;
        }
        return size;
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
        int ans = solve(a0);
        System.out.println(ans);
    }
}
