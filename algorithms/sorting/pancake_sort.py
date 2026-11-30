"""
Pancake Sort

Pancake sort sorts an array by repeatedly finding the maximum element in
the unsorted portion, flipping it to the front, and then flipping the
entire unsorted portion so the maximum lands at the end.

Reference: https://en.wikipedia.org/wiki/Pancake_sorting

Complexity:
    Time:  O(n) best / O(n^2) average / O(n^2) worst
    Space: O(1)
"""

from __future__ import annotations


def pancake_sort(array: list[int]) -> list[int]:
    """Sort an array in ascending order using pancake sort.

    Pancake sort works by repeatedly identifying the maximum element in the
    unsorted prefix ``array[:cur]`` and executing decisive prefix reversals
    (flips) to position that maximum at its target index ``cur - 1``.

    Decisive State Transitions (Worked Example for ``[3, 1, 2]``):
        1. Initial state: ``[3, 1, 2]`` with unsorted window ``cur = 3``.
        2. Locate prefix maximum: ``max(array[:3]) = 3`` at index 0.
        3. Decisive flip: Since 3 is already at index 0, reverse the full
           window ``array[:3]`` to send 3 to the end:
           ``[3, 1, 2] -> [2, 1, 3]`` (3 is now in its final sorted position).
        4. Next window ``cur = 2``: ``max(array[:2]) = 2`` at index 0.
        5. Decisive flip: Reverse window ``array[:2]`` to place 2 at index 1:
           ``[2, 1, 3] -> [1, 2, 3]``.
        6. Final state: ``[1, 2, 3]``.

    Args:
        array: List of integers to sort in-place.

    Returns:
        The sorted list (ascending order).

    Examples:
        >>> from algorithms.sorting.pancake_sort import pancake_sort
        >>> pancake_sort([3, 1, 2])
        [1, 2, 3]
        >>> pancake_sort([2, 2, 1])
        [1, 2, 2]
        >>> pancake_sort([1, 2, 3])
        [1, 2, 3]
        >>> pancake_sort([3, 2, 1])
        [1, 2, 3]
        >>> pancake_sort([])
        []
        >>> pancake_sort([1])
        [1]
    """
    if len(array) <= 1:
        return array

    for cur in range(len(array), 1, -1):
        index_max = array.index(max(array[0:cur]))
        if index_max + 1 != cur:
            if index_max != 0:
                array[: index_max + 1] = reversed(array[: index_max + 1])
            array[:cur] = reversed(array[:cur])
    return array
