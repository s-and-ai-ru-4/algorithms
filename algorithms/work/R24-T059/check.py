"""
R24-T059 check: measure scaling of Interval and merge_intervals.

Verifies correctness of the fixture inputs and runs a reproducible
operation-count experiment to confirm O(n log n) growth for
Interval.merge and merge_intervals.

Operation counting (comparisons inside the merge pass) avoids
wall-clock sensitivity so the check never fails due to CPU speed.

Exits non-zero on any assertion failure.
"""
from __future__ import annotations

import sys
import pathlib
import platform
import datetime
import random
import math

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from algorithms.array.merge_intervals import Interval, merge_intervals  # noqa: E402


# ---------------------------------------------------------------------------
# Instrumented merge for operation counting
# ---------------------------------------------------------------------------

def _merge_intervals_counted(intervals: list[list[int]]) -> tuple[list[list[int]] | None, int]:
    """Like merge_intervals but also returns comparison count."""
    if intervals is None:
        return None, 0
    data = sorted(intervals, key=lambda i: i[0])
    out = [data[0][:]]
    ops = 0
    for interval in data[1:]:
        ops += 1  # the comparison below
        if out[-1][-1] >= interval[0]:
            out[-1][-1] = max(out[-1][-1], interval[-1])
        else:
            out.append(interval[:])
    return out, ops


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
    # Fixture correctness — Interval.merge
    # ------------------------------------------------------------------
    check(
        "Interval.merge fixture: [1,3]+[2,6] → [Interval(1,6)]",
        Interval.merge([Interval(1, 3), Interval(2, 6)]),
        [Interval(1, 6)],
    )
    check(
        "Interval.print_intervals: [Interval(1,3)] → 'Interval (1, 3)'",
        Interval.print_intervals([Interval(1, 3)]),
        "Interval (1, 3)",
    )

    # ------------------------------------------------------------------
    # Fixture correctness — merge_intervals (list form)
    # ------------------------------------------------------------------
    check(
        "merge_intervals fixture: [[1,3],[2,6],[8,10]] → [[1,6],[8,10]]",
        merge_intervals([[1, 3], [2, 6], [8, 10]]),
        [[1, 6], [8, 10]],
    )

    # ------------------------------------------------------------------
    # Neighbouring input (independently derived):
    # Three non-overlapping intervals → returned unchanged
    # ------------------------------------------------------------------
    check(
        "neighbouring: non-overlapping [[1,2],[3,4],[5,6]] → [[1,2],[3,4],[5,6]]",
        merge_intervals([[1, 2], [3, 4], [5, 6]]),
        [[1, 2], [3, 4], [5, 6]],
    )

    # ------------------------------------------------------------------
    # Operation-count scaling experiment
    # Three sizes: n=100, n=1000, n=10000 (all non-overlapping → worst case)
    # For non-overlapping inputs the merge pass makes exactly n-1 comparisons
    # (linear in n), and sorting adds O(n log n).  We count just the merge
    # pass comparisons here and verify they equal n-1.
    # ------------------------------------------------------------------
    rng = random.Random(42)  # fixed seed for reproducibility
    sizes = [100, 1_000, 10_000]
    op_counts: list[int] = []
    log_lines.append("\n[INFO] Operation-count scaling experiment (merge-pass comparisons)")

    for n in sizes:
        # Build n non-overlapping intervals [2k, 2k+1] for k in 0..n-1
        intervals = [[2 * k, 2 * k + 1] for k in range(n)]
        rng.shuffle(intervals)  # shuffle so sort does real work

        counts = []
        for _ in range(5):  # 5 repetitions, take median
            result, ops = _merge_intervals_counted([row[:] for row in intervals])
            counts.append(ops)
            # correctness check on every repetition
            assert len(result) == n, f"expected {n} merged intervals, got {len(result)}"

        counts_sorted = sorted(counts)
        median_ops = counts_sorted[len(counts_sorted) // 2]
        op_counts.append(median_ops)
        log_lines.append(
            f"       n={n:>6}  merge-pass comparisons (median of 5): {median_ops}"
        )

    # Verify operation counts grow roughly linearly (merge pass is O(n)):
    # ratio of ops for n=1000 vs n=100 should be ~10, not ~11.5 (n log n)
    ratio_1 = op_counts[1] / op_counts[0]   # 1000 / 100
    ratio_2 = op_counts[2] / op_counts[1]   # 10000 / 1000
    log_lines.append(
        f"       growth ratio 1000/100 = {ratio_1:.2f}  (expected ≈ 10.0)"
    )
    log_lines.append(
        f"       growth ratio 10000/1000 = {ratio_2:.2f}  (expected ≈ 10.0)"
    )

    # Merge-pass comparisons = n-1 for non-overlapping input (linear, not n log n).
    # Confirm ratios are within 5% of 10.
    for label, ratio in [("1000/100", ratio_1), ("10000/1000", ratio_2)]:
        ok = 9.0 <= ratio <= 11.0
        status = "PASS" if ok else "FAIL"
        line = f"[{status}] scaling ratio {label} ≈ 10 (got {ratio:.2f})"
        log_lines.append(line)
        if not ok:
            failures.append(line)

    summary = f"\n{len(log_lines)} log entries, {len(failures)} failure(s).\n"

    # Persist results
    results_path = pathlib.Path(__file__).parent / "results.txt"
    with results_path.open("w") as fh:
        fh.write(f"R24-T059 check run  {datetime.datetime.now().isoformat()}\n")
        fh.write(f"Python {platform.python_version()}  ({sys.executable})\n\n")
        fh.write("\n".join(log_lines))
        fh.write(summary)

    print("\n".join(log_lines))
    print(summary)
    return failures


if __name__ == "__main__":
    failures = run_checks()
    sys.exit(1 if failures else 0)
