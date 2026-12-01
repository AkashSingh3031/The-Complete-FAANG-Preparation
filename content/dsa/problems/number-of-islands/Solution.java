// Number of Islands
// https://leetcode.com/problems/number-of-islands/
// Time: O(rows * cols)   Space: O(rows * cols)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static int solve(String[] lines) {
        int rows = lines.length, cols = rows > 0 ? lines[0].length() : 0, islands = 0;
        char[][] grid = new char[rows][];
        for (int r = 0; r < rows; r++) grid[r] = lines[r].toCharArray();
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        for (int r = 0; r < rows; r++)
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] != '1') continue;
                islands++;
                Deque<int[]> q = new ArrayDeque<>();
                q.add(new int[] {r, c});
                grid[r][c] = '0'; // mark visited
                while (!q.isEmpty()) {
                    int[] cur = q.poll();
                    for (int d = 0; d < 4; d++) {
                        int nr = cur[0] + dr[d], nc = cur[1] + dc[d];
                        if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] == '1') {
                            grid[nr][nc] = '0';
                            q.add(new int[] {nr, nc});
                        }
                    }
                }
            }
        return islands;
    }

    // ---- input helpers (driver only) ----
    static String[] readLines(BufferedReader br) throws IOException {
        int n = Integer.parseInt(br.readLine().trim());
        String[] lines = new String[n];
        for (int i = 0; i < n; i++) lines[i] = br.readLine();
        return lines;
    }

    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        String[] a0 = readLines(br);
        int ans = solve(a0);
        System.out.println(ans);
    }
}
