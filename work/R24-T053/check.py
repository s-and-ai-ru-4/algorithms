"""Focused cross-check runner for R24-T053 (delete_nth_naive)."""

from __future__ import annotations

import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from algorithms.array.delete_nth import delete_nth_naive

EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def reference_oracle(array: list[int], n: int) -> list[int]:
    """Independent dictionary-based oracle for delete_nth."""
    counts: dict[int, int] = {}
    output: list[int] = []
    for item in array:
        c = counts.get(item, 0)
        if c < n:
            output.append(item)
            counts[item] = c + 1
    return output


def main() -> int:
    # 22 varied inputs covering empty, single-element, repeats, zeros, negative numbers, etc.
    inputs = [
        # Anchors and neighbors
        ([1, 2, 3, 1, 2, 1, 2, 3], 2),
        ([1, 2, 3, 1, 2, 1, 2, 3], 1),
        ([1, 2, 3, 1, 2, 1, 2, 3], 3),
        ([], 0),
        ([], 5),
        ([1], 0),
        ([1], 1),
        ([1, 1, 1, 1], 1),
        ([1, 1, 1, 1], 2),
        ([1, 1, 1, 1], 4),
        ([1, 2, 3], 1),
        ([3, 2, 1], 1),
        ([1, 2, 1, 2], 1),
        ([1, 2, 1, 2], 2),
        ([5, 5, 5, 5, 5], 2),
        ([1, -1, 1, -1], 1),
        ([0, 0, 0], 1),
        ([4, 2, 2, 4, 3, 3, 3], 2),
        ([10, 20, 30, 40], 5),
        ([7, 8, 9, 7, 8, 9, 7], 2),
        ([1, 2, 3, 4, 5, 1], 1),
        ([2, 2, 2, 3, 3, 4], 0),
    ]

    results = []
    for arr, n_val in inputs:
        input_copy = list(arr)
        expected = reference_oracle(arr, n_val)
        actual = delete_nth_naive(input_copy, n_val)
        assert actual == expected, (
            f"delete_nth_naive({arr}, {n_val}) returned {actual}, expected {expected}"
        )
        assert input_copy == arr, "delete_nth_naive mutated its input!"

        # Repeated run to test stability / input isolation
        second_run = delete_nth_naive(list(arr), n_val)
        assert second_run == actual, "Repeated execution produced inconsistent output!"

        results.append({
            "array": arr,
            "n": n_val,
            "expected": expected,
            "actual": actual,
            "passed": True,
        })

    cmd = [
        sys.executable,
        "-m",
        "unittest",
        "tests/test_array.py",
        "-k",
        "TestDeleteNth",
    ]
    proc = subprocess.run(
        cmd,
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        env={"PYTHONPATH": str(ROOT)},
    )
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        return proc.returncode

    evidence = {
        "task": "R24-T053",
        "module": "algorithms/array/delete_nth.py",
        "python_version": platform.python_version(),
        "runner_command": " ".join(cmd),
        "returncode": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
        "cases_tested": len(results),
        "results": results,
    }
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"All R24-T053 checks passed. Evidence written to {EVIDENCE_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
