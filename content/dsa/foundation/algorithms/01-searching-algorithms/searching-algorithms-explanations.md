# Searching Algorithm Explanations

<details>
  <summary><img id="search" src="https://img.shields.io/badge/Binary-Search-brightgreen?style=for-the-badge"></summary>

  <h1> Binary Search</h1>

[BinarySearch Program](java/BinarySearch.java)

- Binary Search is a fast algorithm for searching in a **sorted array**. Binary search works on ordered lists only!
- The algorithm compares the search key `K` with the array's middle element `A[mid]`.
- If they match, the algorithm stops. Otherwise the same step is repeated on the left half if `K < A[mid]`, or on the right half if `K > A[mid]`.
- Each comparison halves the remaining range, so the running time is `O(log n)` with `O(1)` extra space.

# Algorithm: `BinarySearch(A[0...n-1], K)`

1.  This is the non-recursive (iterative) Binary Search algorithm.
2.  Input: an array `A[0...n-1]` sorted in ascending order and a search key `K`.
3.  Output: the index of an element equal to `K`, or `-1` if there is no such element.

        l   = left index  (starts at 0)
        r   = right index (starts at n-1)
        mid = middle index of the current range [l, r]

        l <- 0; r <- n-1
        while l <= r do
            mid <- l + (r - l) / 2        // integer division
            if K = A[mid]  return mid
            else if K < A[mid]  r <- mid - 1
            else  l <- mid + 1
        return -1

# Two details that are easy to get wrong

- **The loop condition is `l <= r`, not `l < r`.** When `l == r` there is still one element left to check. With `l < r`, searching `A = [7]` for `7` would skip the loop and wrongly return `-1`.
- **Compute the middle as `l + (r - l) / 2`, not `(l + r) / 2`.** In languages with fixed-width integers (C, C++, Java), `l + r` can overflow when both are large; `l + (r - l) / 2` gives the same value and cannot overflow.

# Explanation

        Step 1 − Take the sorted array and the search key K as input.
        Step 2 − Left (l) points to the lowest index, 0.
        Step 3 − Right (r) points to the highest index, n-1.
        Step 4 − While Left is smaller than OR EQUAL TO Right, repeat steps 5-8.
        Step 5 − Set mid = l + (r - l) / 2.
        Step 6 − If K equals A[mid], return mid (the index).
        Step 7 − If K is smaller than A[mid], continue in the left half: r = mid - 1.
        Step 8 − Otherwise continue in the right half: l = mid + 1.
        Step 9 − If the loop ends without a match, return -1.

# Worked example

Search `K = 23` in `A = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]` (`n = 10`):

| Step | l | r | mid | A[mid] | Decision |
|---|---|---|---|---|---|
| 1 | 0 | 9 | 4 | 16 | `23 > 16`, so `l = 5` |
| 2 | 5 | 9 | 7 | 56 | `23 < 56`, so `r = 6` |
| 3 | 5 | 6 | 5 | 23 | match, return `5` |

</details>
