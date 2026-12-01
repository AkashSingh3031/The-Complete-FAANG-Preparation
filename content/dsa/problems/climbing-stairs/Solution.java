// Climbing Stairs
// https://leetcode.com/problems/climbing-stairs/
// Time: O(n)   Space: O(1)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static long solve(int n) {
        long prev = 1, cur = 1; // ways(0), ways(1)
        for (int i = 2; i <= n; i++) {
            long next = prev + cur;
            prev = cur;
            cur = next;
        }
        return cur;
    }

    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        int a0 = Integer.parseInt(br.readLine().trim());
        long ans = solve(a0);
        System.out.println(ans);
    }
}
