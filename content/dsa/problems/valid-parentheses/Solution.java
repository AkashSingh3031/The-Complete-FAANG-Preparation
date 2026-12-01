// Valid Parentheses
// https://leetcode.com/problems/valid-parentheses/
// Time: O(n)   Space: O(n)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static boolean solve(String s) {
        Deque<Character> open = new ArrayDeque<>();
        for (char c : s.toCharArray()) {
            if (c == '(' || c == '[' || c == '{') {
                open.push(c);
            } else {
                if (open.isEmpty()) return false;
                char o = open.pop();
                if ((c == ')' && o != '(') || (c == ']' && o != '[') || (c == '}' && o != '{')) return false;
            }
        }
        return open.isEmpty();
    }

    // ---- input helpers (driver only) ----
    static String readStr(BufferedReader br) throws IOException {
        String line = br.readLine();
        return line == null ? "" : line;
    }

    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        String a0 = readStr(br);
        boolean ans = solve(a0);
        System.out.println(ans ? "true" : "false");
    }
}
