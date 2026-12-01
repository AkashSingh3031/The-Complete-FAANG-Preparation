// Merge Intervals
// https://leetcode.com/problems/merge-intervals/
// Time: O(n log n)   Space: O(n)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static int[][] solve(int[][] intervals) {
        Arrays.sort(intervals, (a, b) -> a[0] != b[0] ? Integer.compare(a[0], b[0]) : Integer.compare(a[1], b[1]));
        List<int[]> merged = new ArrayList<>();
        for (int[] cur : intervals) {
            if (!merged.isEmpty() && cur[0] <= merged.get(merged.size() - 1)[1]) {
                int[] last = merged.get(merged.size() - 1);
                last[1] = Math.max(last[1], cur[1]); // overlaps: extend
            } else {
                merged.add(new int[] {cur[0], cur[1]});
            }
        }
        return merged.toArray(new int[0][]);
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

    static int[][] readMatrix(BufferedReader br) throws IOException {
        int n = Integer.parseInt(br.readLine().trim());
        int[][] m = new int[n][];
        for (int i = 0; i < n; i++) m[i] = readInts(br);
        return m;
    }

    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        int[][] a0 = readMatrix(br);
        int[][] ans = solve(a0);
        StringBuilder sb = new StringBuilder();
        for (int[] row : ans) {
            for (int i = 0; i < row.length; i++) sb.append(i > 0 ? " " : "").append(row[i]);
            sb.append("\n");
        }
        System.out.print(sb);
    }
}
