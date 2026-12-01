// Word Break
// https://leetcode.com/problems/word-break/
// Time: O(n^2) substring checks   Space: O(n + dictionary)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static boolean solve(String s, String[] words) {
        Set<String> dict = new HashSet<>(Arrays.asList(words));
        int longest = 0;
        for (String w : words) longest = Math.max(longest, w.length());
        int n = s.length();
        boolean[] dp = new boolean[n + 1]; // dp[i]: first i characters can be segmented
        dp[0] = true;
        for (int i = 1; i <= n; i++)
            for (int j = i - 1; j >= 0 && i - j <= longest; j--)
                if (dp[j] && dict.contains(s.substring(j, i))) {
                    dp[i] = true;
                    break;
                }
        return dp[n];
    }

    // ---- input helpers (driver only) ----
    static String readStr(BufferedReader br) throws IOException {
        String line = br.readLine();
        return line == null ? "" : line;
    }

    static String[] readStrs(BufferedReader br) throws IOException {
        String line = br.readLine();
        if (line == null || line.trim().isEmpty()) return new String[0];
        return line.trim().split("\\s+");
    }

    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        String a0 = readStr(br);
        String[] a1 = readStrs(br);
        boolean ans = solve(a0, a1);
        System.out.println(ans ? "true" : "false");
    }
}
