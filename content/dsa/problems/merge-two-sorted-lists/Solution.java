// Merge Two Sorted Lists
// https://leetcode.com/problems/merge-two-sorted-lists/
// Time: O(n + m)   Space: O(1)
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.*;

public class Solution {
    // ---- solution ----
    static ListNode solve(ListNode a, ListNode b) {
        ListNode dummy = new ListNode(0), tail = dummy;
        while (a != null && b != null) {
            if (a.val <= b.val) { tail.next = a; a = a.next; }
            else { tail.next = b; b = b.next; }
            tail = tail.next;
        }
        tail.next = (a != null) ? a : b;
        return dummy.next;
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

    static class ListNode {
        int val;
        ListNode next;

        ListNode(int val) { this.val = val; }
    }

    static ListNode readList(BufferedReader br) throws IOException {
        ListNode dummy = new ListNode(0), tail = dummy;
        for (int x : readInts(br)) { tail.next = new ListNode(x); tail = tail.next; }
        return dummy.next;
    }

    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        ListNode a0 = readList(br);
        ListNode a1 = readList(br);
        ListNode ans = solve(a0, a1);
        StringBuilder sb = new StringBuilder();
        for (ListNode p = ans; p != null; p = p.next) sb.append(p.val).append(p.next != null ? " " : "");
        System.out.println(sb);
    }
}
