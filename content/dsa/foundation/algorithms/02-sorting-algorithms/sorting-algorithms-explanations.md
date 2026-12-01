# Sorting Algorithm Explanations

| Algorithm | Best | Average | Worst | Extra space | Stable |
|---|---|---|---|---|---|
| Merge Sort | `O(n log n)` | `O(n log n)` | `O(n log n)` | `O(n)` | Yes |
| Quick Sort | `O(n log n)` | `O(n log n)` | `O(n^2)` | `O(log n)` stack | No |
| Selection Sort | `O(n^2)` | `O(n^2)` | `O(n^2)` | `O(1)` | No |
| Bubble Sort | `O(n)` (with early exit) | `O(n^2)` | `O(n^2)` | `O(1)` | Yes |
| Insertion Sort | `O(n)` | `O(n^2)` | `O(n^2)` | `O(1)` | Yes |

<details>
  <summary>
  <img id="sort" src="https://img.shields.io/badge/Merge-Sort-brightgreen?style=for-the-badge"></summary>
  <h1> Merge Sort</h1>

[MergeSort Program](java/MergeSort.java)

- It is one of the best examples of the Divide and Conquer technique.
- It sorts the array `A[0...n-1]` by dividing it into two halves, `A[0...(n/2)-1]` and `A[(n/2)...n-1]`, sorting each half recursively and merging the two sorted halves.

## Algorithm: `MergeSort(A[0...n-1])`

> 1. Sorts array `A[0...n-1]` by recursive merge sort.
> 2. Input: an array `A[0...n-1]` of orderable elements.
> 3. Output: array `A[0...n-1]` sorted in ascending order.

    if n > 1
        m <- n / 2                              // integer division
        copy A[0...m-1]   to B[0...m-1]         // left half,  m elements
        copy A[m...n-1]   to C[0...n-m-1]       // right half, n-m elements
        MergeSort(B[0...m-1])
        MergeSort(C[0...n-m-1])
        Merge(B, C, A)

Note that the right half has `n - m` elements. When `n` is odd it is one element longer than the left half.

## Let's Crack It

- Input: `B = [2, 3, 8, 9]` and `C = [1, 4, 5, 7]`
- Output: `A = [1, 2, 3, 4, 5, 7, 8, 9]` (4 + 4 = 8 elements)

## Algorithm: `Merge(B[0...p-1], C[0...q-1], A[0...p+q-1])`

`p` and `q` are the lengths of `B` and `C`; `A` receives all `p + q` elements.

    i <- 0; j <- 0; k <- 0
    while i < p and j < q do
        if B[i] <= C[j]
            A[k] <- B[i]; i <- i + 1
        else
            A[k] <- C[j]; j <- j + 1
        k <- k + 1
    // after the loop: exactly one of the two arrays still has elements left
    if i = p
        copy C[j...q-1] to A[k...p+q-1]
    else
        copy B[i...p-1] to A[k...p+q-1]

Using `<=` (not `<`) when comparing `B[i]` and `C[j]` keeps equal elements in their original order, which is what makes merge sort stable.

## Explanation

    Step 1 − If the list has only one element it is already sorted; return.
    Step 2 − Divide the list recursively into two halves until it can no longer be divided.
    Step 3 − Merge the smaller sorted lists into a new list in sorted order.

</details>

<details>
  <summary><img id="sort" src="https://img.shields.io/badge/Quick-Sort-brightgreen?style=for-the-badge">
  </summary>
  <h1>Quick Sort</h1>

[QuickSort Program](java/QuickSort.java)

- Quick Sort is another widely used sorting algorithm based on Divide and Conquer.
- It divides the elements by their **value** (merge sort divides by position).
- It rearranges `A[l...r]` around a *pivot* so that everything left of the pivot is `<=` it and everything right of it is `>=` it. This step is called the **partition**.

## Algorithm: `QuickSort(A[l...r])`

1.  Sorts a subarray by quick sort.
2.  Input: a subarray `A[l...r]` of `A[0...n-1]`, defined by its left and right indices `l` and `r`.
3.  Output: subarray `A[l...r]` sorted in ascending order.

        if l < r
            s <- Partition(A[l...r])     // s is the final position of the pivot
            QuickSort(A[l...s-1])
            QuickSort(A[s+1...r])

## Algorithm: `Partition(A[l...r])` (Hoare-style, first element as pivot)

1. Partitions a subarray using its **first** element as the pivot.
2. Input: a subarray `A[l...r]` with `l < r`.
3. Output: the split position `j`; afterwards `A[j]` holds the pivot.

        pivot <- A[l]
        i <- l; j <- r + 1
        repeat
            repeat i <- i + 1 until i >= r or A[i] >= pivot
            repeat j <- j - 1 until A[j] <= pivot
            if i < j
                swap(A[i], A[j])
        until i >= j
        swap(A[l], A[j])                 // put the pivot in its final place
        return j

Why the details matter:

- `i` starts at `l` (the pivot's index) and `j` starts one past the right end, because both are moved **before** they are used.
- The `i >= r` guard stops the left scan at the end of the subarray. Without it, when the pivot is the largest element, `i` would run past `A[r]`.
- The right scan needs no guard: it always stops at `A[l]`, the pivot itself.

## Explanation

    Step 1 − Choose the first element A[l] as the pivot.
    Step 2 − Use two pointers: i scans from the left, j scans from the right.
    Step 3 − Move i right while the values are smaller than the pivot.
    Step 4 − Move j left while the values are greater than the pivot.
    Step 5 − If i < j, the two values are on the wrong sides: swap them and continue.
    Step 6 − When the pointers cross (i >= j), swap the pivot A[l] with A[j].
    Step 7 − The pivot is now in its final position j; sort the two sides recursively.

Choosing the first element as pivot gives the `O(n^2)` worst case on already-sorted input. Picking a random element (or the median of three) and swapping it into `A[l]` first avoids that in practice.

</details>

<details>
    <summary>
        <img id="sort" src="https://img.shields.io/badge/Selection-Sort-brightgreen?style=for-the-badge">
    </summary>
  <h1>Selection Sort</h1>

[SelectionSort Program](java/SelectionSort.java)

## Algorithm: `SelectionSort(A[0...n-1])`

- Arranges the elements of the array in ascending order by selection sort.
- Input: an array `A[0...n-1]` of `n` elements in any order.
- Output: array `A[0...n-1]` sorted in ascending order.

        for i <- 0 to n-2 do
            min <- i
            for j <- i+1 to n-1 do       // find the smallest element in A[i...n-1]
                if A[j] < A[min]
                    min <- j             // position of the smallest element so far
            swap A[i] and A[min]         // exactly ONE swap per pass

`swap A[i] and A[min]` means:

        temp   <- A[i]
        A[i]   <- A[min]
        A[min] <- temp

## Explanation

- We scan the whole array to find the smallest element and exchange it with the first element `A[0]`, which puts the smallest element in its final position.
- Then we scan from the second element, find the smallest of the remaining `n-1` elements and exchange it with `A[1]`.
- In each pass the unsorted part shrinks by one and the sorted part grows by one. Hence the name: we keep *selecting the smallest element*.

  </details>

<details>
    <summary>
        <img id="sort" src="https://img.shields.io/badge/Bubble-Sort-brightgreen?style=for-the-badge">
    </summary>
  <h1>Bubble Sort</h1>

[BubbleSort Program](java/BubbleSort.java)

## Algorithm: `BubbleSort(A[0...n-1])`

- Sorts the array using the bubble sort technique.
- Input: an array `A[0...n-1]` of `n` elements.
- Output: array `A[0...n-1]` sorted in ascending order.

        for i <- 0 to n-2 do
            swapped <- false
            for j <- 0 to n-2-i do
                if A[j] > A[j+1]
                    swap A[j] and A[j+1]
                    swapped <- true
            if not swapped
                break                    // no swaps in a full pass: already sorted

## Explanation

- The algorithm compares adjacent elements and swaps them when the left one is larger (`A[j] > A[j+1]`). After pass `i`, the `i+1` largest elements have "bubbled" to the end.
- It is an in-place algorithm: no extra array is needed.
- The `swapped` flag gives the `O(n)` best case on input that is already sorted.

  </details>

<details>
  <summary><img id="sort" src="https://img.shields.io/badge/Insertion-Sort-brightgreen?style=for-the-badge"></summary>
  <h1>Insertion Sort</h1>

[InsertionSort Program](java/InsertionSort.java)

- Insertion sort builds the sorted array one element at a time, the way most people sort playing cards in their hand.
- The left part `A[0...i-1]` is always sorted. Each step takes the next element `A[i]` and inserts it into its correct place in that sorted part.

## Algorithm: `InsertionSort(A[0...n-1])`

- Input: an array `A[0...n-1]` of `n` orderable elements.
- Output: array `A[0...n-1]` sorted in ascending order.

        for i <- 1 to n-1 do
            key <- A[i]                  // element to insert
            j <- i - 1
            while j >= 0 and A[j] > key do
                A[j+1] <- A[j]           // shift the larger element one place right
                j <- j - 1
            A[j+1] <- key                // drop the key into the gap

## Worked example

Sorting `A = [5, 2, 4, 6, 1]` (the bar separates the sorted part from the rest):

| i | key | Array after the pass |
|---|---|---|
| start | - | `5 \| 2 4 6 1` |
| 1 | 2 | `2 5 \| 4 6 1` |
| 2 | 4 | `2 4 5 \| 6 1` |
| 3 | 6 | `2 4 5 6 \| 1` |
| 4 | 1 | `1 2 4 5 6 \|` |

## Explanation

    Step 1 − Treat the first element as a sorted list of length 1.
    Step 2 − Take the next element as the key.
    Step 3 − Shift every sorted element that is greater than the key one position to the right.
    Step 4 − Insert the key into the gap that opened up.
    Step 5 − Repeat steps 2-4 until every element has been inserted.

- The inner loop uses `A[j] > key` (strictly greater), so equal elements keep their order: insertion sort is stable.
- On nearly sorted input the inner loop barely runs, giving close to `O(n)` time. This is why insertion sort is used for small or almost-sorted ranges inside faster algorithms.

</details>
