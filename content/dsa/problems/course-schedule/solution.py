"""Course Schedule
https://leetcode.com/problems/course-schedule/
Time: O(V + E)   Space: O(V + E)
"""
import sys
from collections import deque


def solve(num_courses, prerequisites):
    unlocks = [[] for _ in range(num_courses)]
    indegree = [0] * num_courses
    for course, before in prerequisites:
        unlocks[before].append(course)  # `before` must come before `course`
        indegree[course] += 1
    ready = deque(c for c in range(num_courses) if indegree[c] == 0)
    taken = 0
    while ready:
        c = ready.popleft()
        taken += 1
        for nxt in unlocks[c]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                ready.append(nxt)
    return taken == num_courses


def main():
    a0 = int(sys.stdin.readline())
    a1 = [list(map(int, sys.stdin.readline().split())) for _ in range(int(sys.stdin.readline()))]
    ans = solve(a0, a1)
    print("true" if ans else "false")


if __name__ == "__main__":
    main()
