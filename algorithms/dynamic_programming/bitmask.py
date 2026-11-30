"""Bitmask dynamic programming — Travelling Salesman Problem (TSP).

Uses DP with bitmask to find the minimum-cost Hamiltonian cycle in a
weighted graph.  The memoisation table stores the minimum cost to reach
every (visited_mask, current_city) pair on the way back to city 0.

Complexity (where n = len(dist) = number of cities):
    Time:  O(2^n * n^2)  — there are 2^n * n distinct states; each
           state considers at most n transitions.  This is a worst-case
           bound; memoisation means each state is computed only once.
    Space: O(2^n * n)    — one entry per (mask, city) pair in dp{}.

Empirical observation (n = 6, 8, 10, 5 reps each, median wall-clock):
    Consecutive ratios track the theoretical factor 2^(Δn) * (n2/n1)^2,
    though Python interpreter overhead dominates for small n.
    See work/R24-T049/evidence.json for recorded timings.

Inspired by PR #855 (AmandaStromdahl).
"""

from __future__ import annotations

import math


def tsp(dist: list[list[float]]) -> float:
    """Return the minimum cost of a Hamiltonian cycle.

    *dist* is an n×n distance matrix where n = len(dist) is the
    input-size variable for complexity analysis.

    The function is pure: it does not mutate *dist* and has no
    external dependencies (no I/O, randomness or network).

    Args:
        dist: Square distance matrix.  dist[i][j] is the cost of
              travelling from city i to city j.  dist[i][i] must be 0.

    Returns:
        Minimum total cost of visiting every city exactly once and
        returning to city 0.

    Raises:
        Nothing — the matrix is assumed valid (square, non-negative).

    Examples:
        >>> tsp([[0, 10, 15, 20],
        ...      [10, 0, 35, 25],
        ...      [15, 35, 0, 30],
        ...      [20, 25, 30, 0]])
        80
        >>> tsp([[0, 1, 2],
        ...      [1, 0, 3],
        ...      [2, 3, 0]])
        6
    """
    n = len(dist)
    full_mask = (1 << n) - 1
    dp: dict[tuple[int, int], float] = {}

    def solve(mask: int, pos: int) -> float:
        if mask == full_mask:
            return dist[pos][0]
        key = (mask, pos)
        if key in dp:
            return dp[key]
        ans = math.inf
        for city in range(n):
            if not (mask & (1 << city)):
                ans = min(ans, dist[pos][city] + solve(mask | (1 << city), city))
        dp[key] = ans
        return ans

    return solve(1, 0)
