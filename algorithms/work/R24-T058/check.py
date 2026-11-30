"""
R24-T058 check: failure-path coverage for multiply (matrix_exponentiation.py).

Exercises the zero-contribution branch of the inner product loop
(algorithms/matrix/matrix_exponentiation.py line ~40):

    result[i][j] += mat_a[i][k] * mat_b[k][j]

When a row of mat_a or a column of mat_b is all zeros, every term in
the summation is 0 and the output cell remains 0.  This is the
"absent result" branch described in the task.

Fixtures used:
  - 1×1 matrix
  - zero-containing matrix (first row all zeros)
  - full zero matrix
  - ordinary valid call after failure cases (confirms caller state is valid)

Exits non-zero if any assertion fails.
"""
from __future__ import annotations

import sys
import pathlib
import platform
import datetime

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from algorithms.matrix.matrix_exponentiation import multiply  # noqa: E402


def run_checks() -> list[str]:
    failures: list[str] = []
    log_lines: list[str] = []

    def check(description: str, actual, expected) -> None:
        status = "PASS" if actual == expected else "FAIL"
        line = (
            f"[{status}] {description}\n"
            f"       expected={expected!r}  actual={actual!r}"
        )
        log_lines.append(line)
        if status == "FAIL":
            failures.append(line)

    # --- 1×1 matrix (smallest supported size) ---
    check(
        "1×1: multiply([[3]], [[7]]) → [[21]]",
        multiply([[3]], [[7]]),
        [[21]],
    )

    # --- Zero-containing matrix: first row all zeros ---
    # Branch: for i=0, every mat_a[0][k]==0 → result[0][j] stays 0
    # (line ~40 of matrix_exponentiation.py)
    check(
        "zero-row branch: first row of mat_a is [0,0] → first row of result is [0,0]",
        multiply([[0, 0], [1, 1]], [[5, 6], [7, 8]]),
        [[0, 0], [12, 14]],
    )

    # --- Full zero matrix ---
    check(
        "full-zero mat_a: every result cell stays 0",
        multiply([[0, 0], [0, 0]], [[9, 8], [7, 6]]),
        [[0, 0], [0, 0]],
    )

    # --- Verify caller-owned state is unchanged after zero-matrix call ---
    mat_a = [[0, 0], [0, 0]]
    mat_b = [[9, 8], [7, 6]]
    _ = multiply(mat_a, mat_b)
    check(
        "inputs not mutated: mat_a unchanged after call",
        mat_a,
        [[0, 0], [0, 0]],
    )
    check(
        "inputs not mutated: mat_b unchanged after call",
        mat_b,
        [[9, 8], [7, 6]],
    )

    # --- Ordinary valid call succeeds after all failure cases ---
    check(
        "ordinary call after failure cases: 2I × [[1,2],[3,4]] → [[2,4],[6,8]]",
        multiply([[2, 0], [0, 2]], [[1, 2], [3, 4]]),
        [[2, 4], [6, 8]],
    )

    # --- identity × matrix = matrix (docstring fixture) ---
    check(
        "identity×matrix: I₂ × [[2,3],[4,5]] → [[2,3],[4,5]]",
        multiply([[1, 0], [0, 1]], [[2, 3], [4, 5]]),
        [[2, 3], [4, 5]],
    )

    summary = f"\n{len(log_lines)} assertions, {len(failures)} failure(s).\n"

    # Persist results
    results_path = pathlib.Path(__file__).parent / "results.txt"
    with results_path.open("w") as fh:
        fh.write(f"R24-T058 check run  {datetime.datetime.now().isoformat()}\n")
        fh.write(f"Python {platform.python_version()}  ({sys.executable})\n\n")
        fh.write("\n".join(log_lines))
        fh.write(summary)

    print("\n".join(log_lines))
    print(summary)
    return failures


if __name__ == "__main__":
    failures = run_checks()
    sys.exit(1 if failures else 0)
