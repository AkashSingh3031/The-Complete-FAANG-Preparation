// Course Schedule
// https://leetcode.com/problems/course-schedule/
// Time: O(V + E)   Space: O(V + E)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static boolean solve(int numCourses, int[][] prerequisites) {
        List<List<Integer>> unlocks = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) unlocks.add(new ArrayList<>());
        int[] indegree = new int[numCourses];
        for (int[] p : prerequisites) {
            unlocks.get(p[1]).add(p[0]); // p[1] must come before p[0]
            indegree[p[0]]++;
        }
        Deque<Integer> ready = new ArrayDeque<>();
        for (int c = 0; c < numCourses; c++)
            if (indegree[c] == 0) ready.add(c);
        int taken = 0;
        while (!ready.isEmpty()) {
            int c = ready.poll();
            taken++;
            for (int next : unlocks.get(c))
                if (--indegree[next] == 0) ready.add(next);
        }
        return taken == numCourses;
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
        int a0 = Integer.parseInt(br.readLine().trim());
        int[][] a1 = readMatrix(br);
        boolean ans = solve(a0, a1);
        System.out.println(ans ? "true" : "false");
    }
}
