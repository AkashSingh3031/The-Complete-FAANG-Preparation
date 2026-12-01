// Longest Substring Without Repeating Characters
// https://leetcode.com/problems/longest-substring-without-repeating-characters/
// Time: O(n)   Space: O(min(n, alphabet))
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static int solve(String s) {
        Map<Character, Integer> last = new HashMap<>(); // character -> last index seen
        int best = 0, left = 0;
        for (int right = 0; right < s.length(); right++) {
            Integer prev = last.get(s.charAt(right));
            if (prev != null) left = Math.max(left, prev + 1);
            last.put(s.charAt(right), right);
            best = Math.max(best, right - left + 1);
        }
        return best;
    }

    // ---- input helpers (driver only) ----
    static String readStr(BufferedReader br) throws IOException {
        String line = br.readLine();
        return line == null ? "" : line;
    }

    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        String a0 = readStr(br);
        int ans = solve(a0);
        System.out.println(ans);
    }
}
