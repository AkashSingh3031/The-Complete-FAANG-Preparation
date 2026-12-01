def recursive_binary_search(array, target, low=0, high=None):
    """Return the index of target in the sorted list `array`, or -1 if absent.

    Works on index bounds instead of slicing, so it runs in O(log n) time
    (slicing copies the list and would make each call O(n)).
    """
    if high is None:
        high = len(array) - 1
    if low > high:
        return -1
    midpoint = low + (high - low) // 2
    if array[midpoint] == target:
        return midpoint
    if array[midpoint] < target:
        return recursive_binary_search(array, target, midpoint + 1, high)
    return recursive_binary_search(array, target, low, midpoint - 1)


def verify(index, target):
    if index != -1:
        print("Target", target, "found at index", index)
    else:
        print("Target", target, "not in list !")


if __name__ == "__main__":
    array = [x for x in range(1, 10)]
    verify(recursive_binary_search(array, 15), 15)
    verify(recursive_binary_search(array, 4), 4)
    assert recursive_binary_search(array, 4) == 3
    assert recursive_binary_search(array, 1) == 0
    assert recursive_binary_search(array, 9) == 8
    assert recursive_binary_search(array, 15) == -1
    assert recursive_binary_search([], 1) == -1
    assert recursive_binary_search([7], 7) == 0
