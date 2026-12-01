# Complexity: A Visual Guide

Time complexity answers one question: **when the input gets bigger, how much more work does the program do?** Big-O describes the shape of that growth and ignores constants.

## The growth rates you will meet

Number of basic steps for an input of size `n` (rounded):

| Big-O | Name | n = 10 | n = 1,000 | n = 1,000,000 | Typical code |
|---|---|---:|---:|---:|---|
| `O(1)` | constant | 1 | 1 | 1 | array index, hash-map lookup |
| `O(log n)` | logarithmic | 3 | 10 | 20 | binary search |
| `O(n)` | linear | 10 | 1,000 | 1,000,000 | one loop over the input |
| `O(n log n)` | linearithmic | 33 | 10,000 | 20,000,000 | merge sort, sorting then scanning |
| `O(n^2)` | quadratic | 100 | 1,000,000 | 10^12 | two nested loops |
| `O(2^n)` | exponential | 1,024 | far too many | far too many | trying every subset |
| `O(n!)` | factorial | 3,628,800 | far too many | far too many | trying every ordering |

The same idea as a picture. Each `#` is roughly a doubling of work when `n` goes from 10 to 1,000:

```text
O(1)        #
O(log n)    ##
O(n)        #######
O(n log n)  ########
O(n^2)      #############
O(2^n)      ################################################## ... (does not fit on the page)
```

## Will it run in time?

A useful rule of thumb: a typical judge performs on the order of 10^8 simple operations per second. Use the input limit to work backwards to the complexity you need.

| Largest `n` in the constraints | Complexity that is usually fast enough |
|---|---|
| up to about 10 | `O(n!)` |
| up to about 20 | `O(2^n)` |
| up to about 500 | `O(n^3)` |
| up to about 5,000 | `O(n^2)` |
| up to about 10^5 or 10^6 | `O(n log n)` or `O(n)` |
| 10^9 or more | `O(log n)` or `O(1)` |

This is an estimate, not a guarantee: the constant factor and the language matter.

## How to read complexity off code

```mermaid
flowchart TD
    A["Look at the code"] --> B{"Is there a loop<br/>or recursion?"}
    B -- No --> C["O(1)"]
    B -- Yes --> D{"How does the remaining<br/>work shrink each step?"}
    D -- "by 1 each time" --> E["O(n) for that loop"]
    D -- "halves each time" --> F["O(log n) for that loop"]
    E --> G{"Is another loop<br/>nested inside?"}
    F --> G
    G -- Yes --> H["Multiply the two"]
    G -- "No, they are one after another" --> I["Add them, keep the larger"]
```

### Rule 1: sequential steps add; keep the biggest term

```python
for x in a:        # n steps
    print(x)
for x in a:        # n steps
    print(x * 2)
# n + n = 2n  ->  O(n)
```

### Rule 2: nested loops multiply

```python
for i in range(n):          # n times
    for j in range(n):      # n times each
        print(i, j)
# n * n  ->  O(n^2)
```

Careful: the inner loop does not always run `n` times.

```python
for i in range(n):
    for j in range(i):      # 0 + 1 + 2 + ... + (n-1) = n(n-1)/2
        print(i, j)
# still O(n^2): constants and lower-order terms are dropped
```

### Rule 3: halving gives a logarithm

```python
while n > 1:
    n //= 2
# n -> n/2 -> n/4 -> ... -> 1 takes about log2(n) steps  ->  O(log n)
```

Binary search is this pattern: each comparison throws away half of the remaining range.

### Rule 4: hidden loops count

Library calls are not free. These are all `O(n)` even though they are one line:

| Operation | Cost |
|---|---|
| `x in some_list` (Python), `list.contains(x)` (Java), `std::find` (C++) | `O(n)` |
| `list.pop(0)` / `list.insert(0, x)` (Python), `ArrayList.remove(0)` (Java) | `O(n)` |
| Slicing `a[1:]`, `substring`, string concatenation in a loop | `O(n)` each time |
| Sorting | `O(n log n)` |
| `x in some_set` / `some_dict[x]` | `O(1)` on average |

So this innocent-looking loop is `O(n^2)`:

```python
for x in a:
    if x in b:      # b is a list: O(n) each time
        count += 1
```

Turning `b` into a set first makes it `O(n)`.

### Rule 5: recursion - count the calls, multiply by the work per call

| Recurrence | Meaning | Result | Example |
|---|---|---|---|
| `T(n) = T(n-1) + O(1)` | one call, problem shrinks by 1 | `O(n)` | factorial |
| `T(n) = T(n/2) + O(1)` | one call, problem halves | `O(log n)` | binary search |
| `T(n) = 2T(n/2) + O(n)` | two half-size calls plus linear work | `O(n log n)` | merge sort |
| `T(n) = 2T(n-1) + O(1)` | two calls, each only 1 smaller | `O(2^n)` | naive Fibonacci, all subsets |

## Space complexity

Space is the **extra** memory you allocate, not counting the input.

| Code | Extra space |
|---|---|
| A few variables | `O(1)` |
| A new array or hash map of size `n` | `O(n)` |
| An `n x n` table | `O(n^2)` |
| Recursion `d` levels deep | `O(d)` for the call stack, even with no arrays |

The last row surprises people: a recursive function that goes `n` levels deep uses `O(n)` memory.

## Best, average and worst case

Big-O usually means the **worst case** unless stated otherwise. Quick sort is the standard example: `O(n log n)` on average but `O(n^2)` when the pivot is always the smallest or largest element. Hash-map operations are `O(1)` on average and `O(n)` in the worst case (many keys colliding).

**Amortized** cost is the average over a sequence of operations. Appending to a dynamic array is `O(1)` amortized: most appends are instant, and the occasional resize that copies everything is rare enough to average out.

## Check yourself

State the time complexity of each, then check the answers below.

```python
# 1
def f1(a):
    total = 0
    for x in a:
        total += x
    return total

# 2
def f2(a):
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            if a[i] == a[j]:
                return True
    return False

# 3
def f3(n):
    count = 0
    i = 1
    while i < n:
        i *= 2
        count += 1
    return count

# 4
def f4(a):
    a.sort()
    for i in range(1, len(a)):
        if a[i] == a[i - 1]:
            return True
    return False

# 5
def f5(n):
    if n <= 1:
        return n
    return f5(n - 1) + f5(n - 2)
```

Answers: (1) `O(n)`. (2) `O(n^2)`. (3) `O(log n)`. (4) `O(n log n)`, the sort dominates the scan. (5) `O(2^n)` time and `O(n)` space for the call stack; memoising it makes it `O(n)` time.

Functions 2 and 4 solve the same problem (does the array contain a duplicate?). A hash set solves it in `O(n)`: see [Contains Duplicate](../../content/dsa/problems/contains-duplicate/problem.md).

Next: [Recursion intuition](recursion-intuition.md).
