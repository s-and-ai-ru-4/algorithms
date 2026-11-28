"""Focused failure/absent-result check runner for R24-T028 (matrix_chain_order)."""

from __future__ import annotations

import json
import platform
import subprocess
import sys
from pathlib import Path

from algorithms.dynamic_programming.matrix_chain_order import matrix_chain_order

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def main() -> int:
    absent_cases = [
        {"input": [], "expected": ([], []), "branch": "n=0, range(2, 0) empty"},
        {"input": [10], "expected": ([[0]], [[0]]), "branch": "n=1, range(2, 1) empty"},
        {
            "input": [10, 20],
            "expected": ([[0, 0], [0, 0]], [[0, 0], [0, 0]]),
            "branch": "n=2, range(2, 2) empty",
        },
    ]

    results = []
    for case in absent_cases:
        caller_copy = list(case["input"])
        actual = matrix_chain_order(caller_copy)
        assert actual == case["expected"], (
            f"matrix_chain_order({case['input']}) returned {actual}, "
            f"expected {case['expected']}"
        )
        assert caller_copy == case["input"], "Caller-owned input list was mutated"
        results.append(
            {
                "input": case["input"],
                "branch": case["branch"],
                "expected": case["expected"],
                "actual": actual,
                "caller_preserved": True,
            }
        )

    zero_cost, _ = matrix_chain_order([2, 0, 3])
    assert zero_cost[1][2] == 0, f"Expected 0 for [2, 0, 3], got {zero_cost[1][2]}"

    valid_cost, _ = matrix_chain_order([30, 35, 15, 5, 10, 20, 25])
    assert valid_cost[1][6] == 15125, f"Expected 15125, got {valid_cost[1][6]}"

    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "tests/test_dynamic_programming.py",
        "-k",
        "TestMatrixChainOrder",
    ]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        return proc.returncode

    pytest_version = subprocess.run(
        [sys.executable, "-m", "pytest", "--version"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()

    evidence = {
        "task": "R24-T028",
        "module": "algorithms/dynamic_programming/matrix_chain_order.py",
        "python_version": platform.python_version(),
        "pytest_version": pytest_version,
        "pytest_command": " ".join(cmd),
        "pytest_returncode": proc.returncode,
        "pytest_stdout": proc.stdout.strip(),
        "absent_result_cases": results,
        "post_failure_valid_calls": {
            "[2, 0, 3]": zero_cost[1][2],
            "[30, 35, 15, 5, 10, 20, 25]": valid_cost[1][6],
        },
    }
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"All R24-T028 checks passed. Evidence written to {EVIDENCE_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
