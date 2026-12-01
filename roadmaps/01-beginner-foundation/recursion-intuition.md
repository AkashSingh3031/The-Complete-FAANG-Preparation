# Recursion Intuition

A recursive function solves a problem by solving a **smaller version of the same problem** and using that answer. Trees, graphs, backtracking, divide and conquer and dynamic programming are all built on it, so it is worth getting comfortable here before moving on.

## The two parts every recursive function needs

1. **Base case:** an input so small that the answer is known immediately. Without it the function never stops.
2. **Recursive case:** reduce the problem towards the base case, call yourself, and combine the result.

```python
def factorial(n):
    if n <= 1:                       # base case
        return 1
    return n * factorial(n - 1)      # recursive case: smaller input, then combine
```

## The leap of faith

Do not try to follow every call in your head. Instead:

1. **Assume** the function already works for any smaller input.
2. Ask: given that answer, how do I finish the job for the current input?
3. Check that the input really gets smaller and that the base case is reached.

For `factorial(5)`: assume `factorial(4)` correctly returns 24. Then the answer is `5 * 24`. That is the whole reasoning.

## What actually happens: the call stack

Each call waits for the call it made. The waiting calls are stored on the call stack and finish in reverse order.

```mermaid
sequenceDiagram
    participant C as caller
    participant F3 as factorial(3)
    participant F2 as factorial(2)
    participant F1 as factorial(1)
    C->>F3: call
    F3->>F2: call, then wait
    F2->>F1: call, then wait
    F1-->>F2: return 1 (base case)
    F2-->>F3: return 2 * 1 = 2
    F3-->>C: return 3 * 2 = 6
```

Two consequences:

- A recursion that goes `d` levels deep uses `O(d)` memory for the stack, even if it creates no arrays.
- If the depth is very large the program crashes with a stack overflow (Python raises `RecursionError` at a depth of about 1,000 by default). A loop does not have this limit.

## One call vs many calls: the call tree

When a function calls itself more than once, the calls form a tree. The number of nodes in that tree is the amount of work.

```python
def fib(n):
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)
```

```mermaid
flowchart TD
    A["fib(4)"] --> B["fib(3)"]
    A --> C["fib(2)"]
    B --> D["fib(2)"]
    B --> E["fib(1)"]
    C --> F["fib(1)"]
    C --> G["fib(0)"]
    D --> H["fib(1)"]
    D --> I["fib(0)"]
```

`fib(2)` is computed twice here; for larger `n` the repetition explodes, which is why this version is `O(2^n)`. Remembering each answer the first time it is computed (**memoisation**) removes the repeated subtrees and makes it `O(n)`:

```python
def fib_memo(n, memo=None):
    if memo is None:
        memo = {}
    if n <= 1:
        return n
    if n not in memo:
        memo[n] = fib_memo(n - 1, memo) + fib_memo(n - 2, memo)
    return memo[n]
```

That single idea, recursion plus remembering answers, is dynamic programming. See [Climbing Stairs](../../content/dsa/problems/climbing-stairs/problem.md).

## A recipe for writing a recursive solution

| Step | Question to answer | Example: sum of a list |
|---|---|---|
| 1 | What does the function return, in one sentence? | "The sum of `a[i:]`" |
| 2 | What is the smallest input and its answer? | Empty range: `0` |
| 3 | How do I make the input smaller? | Move `i` forward by one |
| 4 | How do I build my answer from the smaller answer? | `a[i] + (sum of the rest)` |

```python
def total(a, i=0):
    if i == len(a):                 # step 2
        return 0
    return a[i] + total(a, i + 1)   # steps 3 and 4
```

## The three patterns you will reuse

### 1. Linear recursion: shrink by one

Factorial, sum of a list, reversing a linked list, walking down one branch of a tree.

### 2. Divide and conquer: split, solve each part, combine

Binary search (one half), merge sort (both halves), maximum depth of a tree.

```python
def max_depth(node):
    if node is None:
        return 0
    return 1 + max(max_depth(node.left), max_depth(node.right))
```

This is the full solution to [Maximum Depth of Binary Tree](../../content/dsa/problems/maximum-depth-of-binary-tree/problem.md).

### 3. Backtracking: choose, explore, undo

Generate every possibility by making a choice, recursing, then undoing the choice.

```python
def subsets(items):
    result, current = [], []

    def explore(i):
        if i == len(items):
            result.append(current.copy())   # record one complete answer
            return
        explore(i + 1)                      # choice 1: skip items[i]
        current.append(items[i])            # choice 2: take items[i]
        explore(i + 1)
        current.pop()                       # undo the choice (backtrack)

    explore(0)
    return result
```

`subsets([1, 2, 3])` returns all 8 subsets. Each element is either skipped or taken, so there are `2^n` leaves in the call tree.

## Recursion or a loop?

| Use recursion when | Use a loop when |
|---|---|
| The data is recursive: trees, nested structures, graphs | The data is a flat sequence |
| The problem splits into independent sub-problems | You only move in one direction and keep a little state |
| You need to explore choices and undo them | The depth could be very large (stack overflow risk) |

Any recursion can be rewritten with an explicit stack. Interviewers sometimes ask for both versions.

## Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Missing or unreachable base case | Stack overflow / `RecursionError` | Check that every path makes the input smaller and reaches the base case |
| Forgetting to `return` the recursive call | The function returns `None` or garbage | `return f(smaller)`, not just `f(smaller)` |
| Sharing one mutable list across branches without undoing changes | Wrong or duplicated answers in backtracking | Undo after recursing, and store a **copy** of the result |
| Recomputing the same sub-problem | Correct but far too slow | Memoise |
| Slicing the input on every call (`a[1:]`) | Hidden `O(n)` per call, `O(n^2)` overall | Pass an index instead of a new list |

## Practice ladder

Do these in order; write each from a blank file.

1. `power(base, exponent)` using `power(base, exponent // 2)` so it runs in `O(log exponent)`.
2. Check whether a string is a palindrome recursively.
3. Binary search written recursively: compare with [`02-recursive-binary-search.py`](../../content/dsa/foundation/algorithms/01-searching-algorithms/python/02-recursive-binary-search.py).
4. [Reverse Linked List](../../content/dsa/problems/reverse-linked-list/problem.md), recursively and iteratively.
5. [Invert Binary Tree](../../content/dsa/problems/invert-binary-tree/problem.md).
6. All subsets and all permutations of a list (draw the call tree first).
7. More exercises: [`content/dsa/foundation/data-structures/03-recursion`](../../content/dsa/foundation/data-structures/03-recursion) and [`09-backtracking`](../../content/dsa/foundation/algorithms/09-backtracking).

Next: [Git basics](git-basics.md).
