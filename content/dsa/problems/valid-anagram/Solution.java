// Valid Anagram
// https://leetcode.com/problems/valid-anagram/
// Time: O(n)   Space: O(1)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static boolean solve(String s, String t) {
        if (s.length() != t.length()) return false;
        int[] count = new int[26];
        for (int i = 0; i < s.length(); i++) {
            count[s.charAt(i) - 'a']++;
            count[t.charAt(i) - 'a']--;
        }
        for (int c : count)
            if (c != 0) return false;
        return true;
    }

    // ---- input helpers (driver only) ----
    static String readStr(BufferedReader br) throws IOException {
        String line = br.readLine();
        return line == null ? "" : line;
    }

    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        String a0 = readStr(br);
        String a1 = readStr(br);
        boolean ans = solve(a0, a1);
        System.out.println(ans ? "true" : "false");
    }
}
