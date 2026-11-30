"""
Trimmed Mean
Compute the mean of an array after discarding a given percentage of the
highest and lowest values. Useful for robust averaging in scoring systems.
Reference: https://en.wikipedia.org/wiki/Truncated_mean
Complexity:
    Time:  O(n log n) due to sorting
    Space: O(n) for the trimmed copy
"""
from __future__ import annotations


def trimmean(array: list[float], percentage: float) -> float:
    """Calculate the trimmed mean of an array.

    Discards the top and bottom halves of the given percentage before
    computing the arithmetic mean.  The original list is sorted in-place
    as a side effect.

    Args:
        array: List of numeric values.
        percentage: Total percentage to trim (split equally between
            top and bottom). E.g., 20 trims the top 10% and bottom 10%.

    Returns:
        The trimmed arithmetic mean.

    Examples:
        The decisive state transition is computing ``trim_count``, which
        determines how many values are dropped from each end before the
        mean is taken.

        >>> values = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        >>> trimmean(values, 20)
        5.5
        >>> values                          # list is sorted in-place
        [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

        Step-by-step for the call above:
        >>> trim_count = int(len(values) * 20 / 200)   # int(10 * 0.1) == 1
        >>> trimmed = values[trim_count : len(values) - trim_count]
        >>> trimmed                         # one value removed from each end
        [2, 3, 4, 5, 6, 7, 8, 9]

        A 20% trim removes 10% from each end. With ten values,
        one value is excluded from each end, leaving eight values.
        Their mean is (2+3+4+5+6+7+8+9)/8 = 44/8 = 5.5.

        Neighbouring supported input — eleven values, 20% trim:
        >>> trimmean([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], 20)
        6.0

        Zero trim returns the plain mean (no values removed):
        >>> trimmean([5, 1, 4, 2, 3], 0)
        3.0
    """
    ratio = percentage / 200
    array.sort()
    trim_count = int(len(array) * ratio)
    trimmed = array[trim_count : len(array) - trim_count]
    total = 0
    for value in trimmed:
        total += value
    return total / len(trimmed)
