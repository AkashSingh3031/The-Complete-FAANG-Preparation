// Group Anagrams
// https://leetcode.com/problems/group-anagrams/
// Time: O(n * k log k)   Space: O(n * k)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static List<List<String>> solve(String[] words) {
        Map<String, List<String>> groups = new HashMap<>();
        for (String w : words) {
            char[] chars = w.toCharArray();
            Arrays.sort(chars);
            groups.computeIfAbsent(new String(chars), k -> new ArrayList<>()).add(w);
        }
        List<List<String>> ans = new ArrayList<>(groups.values());
        for (List<String> g : ans) Collections.sort(g);
        ans.sort((a, b) -> a.get(0).compareTo(b.get(0))); // canonical order for testing
        return ans;
    }

    // ---- input helpers (driver only) ----
    static String[] readStrs(BufferedReader br) throws IOException {
        String line = br.readLine();
        if (line == null || line.trim().isEmpty()) return new String[0];
        return line.trim().split("\\s+");
    }

    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        String[] a0 = readStrs(br);
        List<List<String>> ans = solve(a0);
        StringBuilder sb = new StringBuilder();
        for (List<String> row : ans) sb.append(String.join(" ", row)).append("\n");
        System.out.print(sb);
    }
}
