// Longest Palindromic Substring
// https://leetcode.com/problems/longest-palindromic-substring/
// Time: O(n^2)   Space: O(1)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static String solve(String s) {
        int n = s.length(), bestStart = 0, bestLen = 0;
        for (int center = 0; center < 2 * n - 1; center++) {
            int lo = center / 2, hi = lo + center % 2; // odd length when center is even
            while (lo >= 0 && hi < n && s.charAt(lo) == s.charAt(hi)) {
                lo--;
                hi++;
            }
            int len = hi - lo - 1;
            if (len > bestLen) {
                bestLen = len;
                bestStart = lo + 1;
            }
        }
        return s.substring(bestStart, bestStart + bestLen);
    }

    // ---- input helpers (driver only) ----
    static String readStr(BufferedReader br) throws IOException {
        String line = br.readLine();
        return line == null ? "" : line;
    }

    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        String a0 = readStr(br);
        String ans = solve(a0);
        System.out.println(ans);
    }
}
