"""Focused boundary check runner for R24-T032 (prime_check)."""

from __future__ import annotations

import json
import platform
import subprocess
import sys
from pathlib import Path

from algorithms.math.prime_check import prime_check

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def main() -> int:
    boundary_cases = [
        {
            "input": -5,
            "expected": False,
            "category": "unsupported/interior_non_positive",
        },
        {"input": 0, "expected": False, "category": "boundary_zero"},
        {"input": 1, "expected": False, "category": "boundary_below_smallest_prime"},
        {"input": 2, "expected": True, "category": "boundary_smallest_prime"},
        {"input": 3, "expected": True, "category": "interior_prime"},
        {"input": 4, "expected": False, "category": "boundary_smallest_composite"},
        {"input": 9, "expected": False, "category": "boundary_odd_composite"},
        {"input": 11, "expected": True, "category": "boundary_prime_below_12"},
        {"input": 12, "expected": False, "category": "boundary_exclusive_upper_12"},
    ]

    results = []
    for case in boundary_cases:
        actual = prime_check(case["input"])
        assert actual is case["expected"], (
            f"prime_check({case['input']}) returned {actual}, "
            f"expected {case['expected']}"
        )
        results.append({**case, "actual": actual, "passed": True})

    exclusive_primes = [n for n in range(12) if prime_check(n)]
    expected_primes = [2, 3, 5, 7, 11]
    assert exclusive_primes == expected_primes, (
        f"range(12) primes were {exclusive_primes}, expected {expected_primes}"
    )

    cmd = [sys.executable, "-m", "pytest", "tests/test_math.py", "-k", "TestPrimeTest"]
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
        "task": "R24-T032",
        "module": "algorithms/math/prime_check.py",
        "python_version": platform.python_version(),
        "pytest_version": pytest_version,
        "pytest_command": " ".join(cmd),
        "pytest_returncode": proc.returncode,
        "pytest_stdout": proc.stdout.strip(),
        "boundary_cases": results,
        "exclusive_range_12": {
            "expected": expected_primes,
            "actual": exclusive_primes,
            "passed": True,
        },
    }
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"All R24-T032 checks passed. Evidence written to {EVIDENCE_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
