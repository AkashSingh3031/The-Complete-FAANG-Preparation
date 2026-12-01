// 3Sum
// https://leetcode.com/problems/3sum/
// Time: O(n^2)   Space: O(1) extra
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static int[][] solve(int[] nums) {
        Arrays.sort(nums);
        List<int[]> ans = new ArrayList<>();
        int n = nums.length;
        for (int i = 0; i + 2 < n && nums[i] <= 0; i++) {
            if (i > 0 && nums[i] == nums[i - 1]) continue; // skip duplicate first element
            int lo = i + 1, hi = n - 1;
            while (lo < hi) {
                long sum = (long) nums[i] + nums[lo] + nums[hi];
                if (sum < 0) lo++;
                else if (sum > 0) hi--;
                else {
                    ans.add(new int[] {nums[i], nums[lo], nums[hi]});
                    lo++;
                    hi--;
                    while (lo < hi && nums[lo] == nums[lo - 1]) lo++;
                    while (lo < hi && nums[hi] == nums[hi + 1]) hi--;
                }
            }
        }
        return ans.toArray(new int[0][]);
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

    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        int[] a0 = readInts(br);
        int[][] ans = solve(a0);
        StringBuilder sb = new StringBuilder();
        for (int[] row : ans) {
            for (int i = 0; i < row.length; i++) sb.append(i > 0 ? " " : "").append(row[i]);
            sb.append("\n");
        }
        System.out.print(sb);
    }
}
