# Product of Array Except Self

**Level:** intermediate · **Topics:** array, prefix-sum · **Sheets:** blind-75, neetcode-150 · [Original problem](https://leetcode.com/problems/product-of-array-except-self/)

## Problem

Return an array `answer` where `answer[i]` is the product of all elements of `nums` except `nums[i]`. Do it in `O(n)` without using division.

### Input / output format (used by `tests.json`)

Line 1: `nums`. Output: the result array.

Example input:

```text
1 2 3 4
```

Example output:

```text
24 12 8 6
```

## Layer 1 - Intuition (beginner)

For each index multiply all the other elements: `O(n^2)`. Dividing the total product by `nums[i]` is tempting but breaks when the array contains a zero (and division is forbidden).

## Layer 2 - Optimal approach (intermediate)

`answer[i]` = (product of everything left of `i`) x (product of everything right of `i`). First pass: fill `answer[i]` with the prefix product. Second pass from the right: multiply by a running suffix product. The output array doubles as the prefix array, so no extra arrays are needed.

**Complexity:** time `O(n)`, space `O(1) extra`.

## Layer 3 - Going deeper (experienced)

- The same prefix/suffix decomposition answers 'aggregate of everything except me' for any associative operation (gcd, min, xor).
- With zeros: one zero makes every entry `0` except at that index; two or more zeros make the whole answer `0`. The prefix/suffix method handles this without special cases.

## Solutions

[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.
