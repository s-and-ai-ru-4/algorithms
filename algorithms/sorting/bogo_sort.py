"""
Bogo Sort

Bogo sort repeatedly shuffles the array at random until it happens to be
sorted.  It is extremely inefficient and used only for educational purposes.

Reference: https://en.wikipedia.org/wiki/Bogosort

Complexity:
    Time:  O(n) best / O(n * n!) average / O(infinity) worst
    Space: O(1)
"""

from __future__ import annotations

import random


def bogo_sort(array: list[int]) -> list[int]:
    """Sort an array in non-decreasing (ascending) order in place via bogo sort.

    Repeatedly applies ``random.shuffle(array)`` while ``_is_sorted(array)``
    is ``False``. The decisive state transition occurs when a shuffle lands on
    a permutation where every adjacent pair satisfies ``array[i] <= array[i + 1]``,
    flipping ``_is_sorted(array)`` to ``True`` and exiting the loop.

    With ``random.seed(0)`` on ``[3, 1, 2]``:
        - Initial state: ``[3, 1, 2]`` (``_is_sorted`` is ``False``; ``3 > 1``)
        - Intermediate shuffle 1: ``[3, 2, 1]`` (still unsorted; ``3 > 2``)
        - Shuffle 2 (decisive transition): ``[1, 2, 3]`` (``_is_sorted`` becomes
          ``True``; loop terminates and returns ``array``)

    Args:
        array: List of integers to sort in place.

    Returns:
        The same list object, sorted in non-decreasing (ascending) order.

    Examples:
        >>> import random
        >>> random.seed(0)
        >>> bogo_sort([3, 1, 2])
        [1, 2, 3]
        >>> bogo_sort([2, 2, 1])
        [1, 2, 2]
        >>> bogo_sort([1, 2, 3])
        [1, 2, 3]
        >>> bogo_sort([3, 2, 1])
        [1, 2, 3]
        >>> bogo_sort([])
        []
        >>> bogo_sort([1])
        [1]
    """
    while not _is_sorted(array):
        random.shuffle(array)
    return array


def _is_sorted(array: list[int]) -> bool:
    """Return True if *array* is in non-decreasing order."""
    return all(
        array[i] <= array[i + 1] for i in range(len(array) - 1)
    )
