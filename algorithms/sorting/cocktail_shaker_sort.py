"""
Cocktail Shaker Sort

Cocktail shaker sort is a variation of bubble sort that traverses the
list alternately from left-to-right and right-to-left.

Reference: https://en.wikipedia.org/wiki/Cocktail_shaker_sort

Complexity:
    Time:  O(n) best / O(n^2) average / O(n^2) worst
    Space: O(1)
"""

from __future__ import annotations


def cocktail_shaker_sort(array: list[int]) -> list[int]:
    """Sort an array in ascending order using cocktail shaker sort.

    Sorts in-place and returns the same list object.  The forward pass
    (``for i in range(1, n)``) must inspect every adjacent pair up to
    index n-1; shrinking that bound to ``n - 1`` leaves the last pair
    unswapped on inputs such as ``[2, 2, 1]`` (a ``>=``-like boundary
    mutation is the classic one-line mistake the regression tests
    below protect against).

    Args:
        array: List of integers to sort.

    Returns:
        The same list, sorted in ascending order.

    Examples:
        >>> cocktail_shaker_sort([3, 1, 2])
        [1, 2, 3]
        >>> cocktail_shaker_sort([2, 2, 1])
        [1, 2, 2]
        >>> cocktail_shaker_sort([3, 2, 1])
        [1, 2, 3]
        >>> cocktail_shaker_sort([1, 2, 3])
        [1, 2, 3]
        >>> cocktail_shaker_sort([1])
        [1]
    """
    n = len(array)
    swapped = True
    while swapped:
        swapped = False
        for i in range(1, n):
            if array[i - 1] > array[i]:
                array[i - 1], array[i] = array[i], array[i - 1]
                swapped = True
        if not swapped:
            return array
        swapped = False
        for i in range(n - 1, 0, -1):
            if array[i - 1] > array[i]:
                array[i - 1], array[i] = array[i], array[i - 1]
                swapped = True
    return array
