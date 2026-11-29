"""Focused mutation-resistance check runner for R24-T030 (is_prime)."""

from __future__ import annotations

import json
import math
import platform
import subprocess
import sys
from pathlib import Path

from algorithms.math.rabin_miller import is_prime

ROOT = Path(__file__).resolve().parents[2]
SOURCE_PATH = ROOT / "algorithms" / "math" / "rabin_miller.py"
EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def check_contract(fn) -> None:
    """Run the protected boundary and composite-9 assertions on fn."""
    assert fn(1, 5) is False, "1 must not be prime"
    assert fn(2, 5) is True, "2 must be prime"
    assert fn(3, 5) is True, "3 must be prime"
    assert fn(4, 5) is False, "4 must not be prime"
    assert fn(9, 10) is False, "composite 9 must be rejected"
    assert fn(11, 10) is True, "11 must be prime"

    emitted = [n for n in range(12) if fn(n, 10)]
    assert emitted == [2, 3, 5, 7, 11], f"range(12) emitted {emitted}"
    for p in emitted:
        for d in range(2, math.isqrt(p) + 1):
            assert p % d != 0, f"{p} has divisor {d}"


def build_in_memory_mutant():
    """Create a one-line mutant of is_prime in memory without touching disk."""
    src = SOURCE_PATH.read_text(encoding="utf-8")
    target = "        return True\n\n    if n < 5:"
    replacement = "        return False\n\n    if n < 5:"
    assert target in src, "Expected witness fallback line not found in source"
    mutated_src = src.replace(target, replacement, 1)
    namespace: dict = {}
    exec(compile(mutated_src, "<rabin_miller_mutant>", "exec"), namespace)
    return namespace["is_prime"]


def main() -> int:
    check_contract(is_prime)

    mutant_is_prime = build_in_memory_mutant()
    mutant_caught = False
    mutant_error = ""
    try:
        check_contract(mutant_is_prime)
    except AssertionError as exc:
        mutant_caught = True
        mutant_error = str(exc)

    assert mutant_caught, "Regression check failed to catch the one-line mutant!"

    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "tests/test_math.py",
        "-k",
        "TestRabinMiller",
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
        "task": "R24-T030",
        "module": "algorithms/math/rabin_miller.py",
        "python_version": platform.python_version(),
        "pytest_version": pytest_version,
        "pytest_command": " ".join(cmd),
        "pytest_returncode": proc.returncode,
        "pytest_stdout": proc.stdout.strip(),
        "original_range_12": [n for n in range(12) if is_prime(n, 10)],
        "original_is_prime_9": is_prime(9, 10),
        "mutant_description": (
            "Changed _valid_witness final 'return True' to 'return False'"
        ),
        "mutant_caught": mutant_caught,
        "mutant_error": mutant_error,
    }
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(
        f"All R24-T030 checks passed (mutant caught: {mutant_error}). "
        f"Evidence written to {EVIDENCE_PATH}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
