"""
R24-T060 check: mutation-resistant tests for cocktail_shaker_sort.

Protected condition
-------------------
Forward pass uses ``range(1, n)`` (line ~36 of cocktail_shaker_sort.py).
Shrinking that to ``range(1, n - 1)`` is a plausible one-line mistake
that skips the final adjacent comparison (index n-2 vs n-1).

Discriminating input
--------------------
``[2, 2, 1]`` → expected ``[1, 2, 2]``

With the mutant (``range(1, n - 1)``):
  - Forward pass only compares indices (0,1); sees 2 >= 2 — no swap.
  - ``swapped`` stays False → early return → ``[2, 2, 1]`` returned unchanged.

With the original (``range(1, n)``):
  - Forward pass compares (0,1) and (1,2); swaps 2 and 1 → ``[2, 1, 2]``.
  - Backward pass compares (1,0); swaps 2 and 1 → ``[1, 2, 2]`` ✓

The test below catches this mutation.  The final implementation contains
no mutation or test-only branch.

Exits non-zero on any assertion failure.
"""
from __future__ import annotations

import sys
import pathlib
import platform
import datetime

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from algorithms.sorting.cocktail_shaker_sort import cocktail_shaker_sort  # noqa: E402


def run_checks() -> list[str]:
    failures: list[str] = []
    log_lines: list[str] = []

    def check(desc: str, actual, expected) -> None:
        status = "PASS" if actual == expected else "FAIL"
        line = (
            f"[{status}] {desc}\n"
            f"       expected={expected!r}  actual={actual!r}"
        )
        log_lines.append(line)
        if status == "FAIL":
            failures.append(line)

    # ------------------------------------------------------------------
    # Fixture inputs from the issue
    # ------------------------------------------------------------------
    check(
        "[3, 1, 2] → [1, 2, 3]  (fixture)",
        cocktail_shaker_sort([3, 1, 2]),
        [1, 2, 3],
    )
    # Discriminating input — catches range(1, n-1) mutation
    check(
        "[2, 2, 1] → [1, 2, 2]  (discriminating: catches forward-pass boundary mutation)",
        cocktail_shaker_sort([2, 2, 1]),
        [1, 2, 2],
    )
    check(
        "already ordered [1, 2, 3] → [1, 2, 3]",
        cocktail_shaker_sort([1, 2, 3]),
        [1, 2, 3],
    )
    check(
        "reversed [3, 2, 1] → [1, 2, 3]",
        cocktail_shaker_sort([3, 2, 1]),
        [1, 2, 3],
    )
    check(
        "single element [1] → [1]  (smallest supported)",
        cocktail_shaker_sort([1]),
        [1],
    )

    # ------------------------------------------------------------------
    # Return contract: same list object is returned (in-place sort)
    # ------------------------------------------------------------------
    arr = [3, 1, 2]
    result = cocktail_shaker_sort(arr)
    same_object = result is arr
    status = "PASS" if same_object else "FAIL"
    line = f"[{status}] return contract: returned object is the same list (in-place sort)"
    log_lines.append(line)
    if not same_object:
        failures.append(line)

    # ------------------------------------------------------------------
    # Multiplicities preserved
    # ------------------------------------------------------------------
    check(
        "multiplicities preserved: [4, 2, 2, 1] → [1, 2, 2, 4]",
        cocktail_shaker_sort([4, 2, 2, 1]),
        [1, 2, 2, 4],
    )

    summary = f"\n{len(log_lines)} assertions, {len(failures)} failure(s).\n"

    # Persist results
    results_path = pathlib.Path(__file__).parent / "results.txt"
    with results_path.open("w") as fh:
        fh.write(f"R24-T060 check run  {datetime.datetime.now().isoformat()}\n")
        fh.write(f"Python {platform.python_version()}  ({sys.executable})\n\n")
        fh.write("\n".join(log_lines))
        fh.write(summary)

    print("\n".join(log_lines))
    print(summary)
    return failures


if __name__ == "__main__":
    failures = run_checks()
    sys.exit(1 if failures else 0)
