"""
R24-T057 check: executable documentation for trimmean.

Runs focused assertions against algorithms.array.trimmean.trimmean to
verify every example shown in the updated docstring.  Exits non-zero on
any assertion failure so CI and manual review both catch regressions.

Tool versions are written to work/R24-T057/results.txt alongside the
assertion log.
"""
from __future__ import annotations

import sys
import pathlib
import platform
import datetime

# ---------------------------------------------------------------------------
# Make the repo root importable when running from any working directory.
# ---------------------------------------------------------------------------
REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from algorithms.array.trimmean import trimmean  # noqa: E402


def run_checks() -> list[str]:
    """Execute all assertions; return a list of failure messages."""
    failures: list[str] = []

    cases: list[tuple[list[float], float, float, str]] = [
        # (input_list, percentage, expected, description)
        ([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 20, 5.5,
         "fixture: 10-element list, 20% trim → 5.5"),
        ([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], 20, 6.0,
         "neighbouring: 11-element list, 20% trim → 6.0"),
        ([5, 1, 4, 2, 3], 0, 3.0,
         "zero trim: mean of unsorted [5,1,4,2,3] → 3.0"),
        ([10, 20, 30], 0, 20.0,
         "zero trim: 3-element list → plain mean 20.0"),
        ([1, 100], 0, 50.5,
         "zero trim: 2-element list → plain mean 50.5"),
    ]

    log_lines: list[str] = []
    for arr, pct, expected, desc in cases:
        actual = trimmean(list(arr), pct)   # copy so we don't share state
        status = "PASS" if actual == expected else "FAIL"
        log_lines.append(
            f"[{status}] {desc}\n"
            f"       input={arr!r}  percentage={pct}\n"
            f"       expected={expected}  actual={actual}"
        )
        if status == "FAIL":
            failures.append(log_lines[-1])

    # Also verify the in-place sort side-effect documented in the docstring.
    mut = [5, 1, 4, 2, 3]
    trimmean(mut, 0)
    sort_ok = mut == [1, 2, 3, 4, 5]
    status = "PASS" if sort_ok else "FAIL"
    line = f"[{status}] side-effect: input list is sorted in-place → {mut!r}"
    log_lines.append(line)
    if not sort_ok:
        failures.append(line)

    # Persist results
    results_path = pathlib.Path(__file__).parent / "results.txt"
    with results_path.open("w") as fh:
        fh.write(f"R24-T057 check run  {datetime.datetime.now().isoformat()}\n")
        fh.write(f"Python {platform.python_version()}  ({sys.executable})\n\n")
        fh.write("\n".join(log_lines))
        fh.write("\n")
        summary = f"\n{len(cases) + 1} assertions, {len(failures)} failure(s).\n"
        fh.write(summary)

    print("\n".join(log_lines))
    print(summary)
    return failures


if __name__ == "__main__":
    failures = run_checks()
    sys.exit(1 if failures else 0)
