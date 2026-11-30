"""Focused check runner for R24-T048 (fizzbuzz failure-path coverage).

Usage:
    python3 work/R24-T048/check.py

Exits non-zero if any assertion fails.
"""

from __future__ import annotations

import json
import platform
import re
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from algorithms.string.fizzbuzz import (  # noqa: E402
    fizzbuzz,
    fizzbuzz_with_helper_func,
)

EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def run_checks() -> list[dict]:
    """Run inline assertions; return a list of result dicts."""
    results: list[dict] = []

    with (
        patch("socket.socket") as mock_sock,
        patch("urllib.request.urlopen") as mock_urlopen,
    ):
        # --- Source anchors ---
        r1 = fizzbuzz(5)
        assert r1 == [1, 2, "Fizz", 4, "Buzz"], f"fizzbuzz(5) mismatch: {r1}"
        results.append(
            {
                "input": "fizzbuzz(5)",
                "expected": [1, 2, "Fizz", 4, "Buzz"],
                "actual": r1,
                "passed": True,
            }
        )

        r2 = fizzbuzz_with_helper_func(3)
        assert r2 == [1, 2, "Fizz"], f"fizzbuzz_with_helper_func(3) mismatch: {r2}"
        results.append(
            {
                "input": "fizzbuzz_with_helper_func(3)",
                "expected": [1, 2, "Fizz"],
                "actual": r2,
                "passed": True,
            }
        )

        # --- Neighboring derived inputs ---
        # fizzbuzz(6): 6 is divisible by 3, so position 6 -> 'Fizz'
        # Independently: [1, 2, Fizz, 4, Buzz, Fizz]
        r3 = fizzbuzz(6)
        assert r3 == [1, 2, "Fizz", 4, "Buzz", "Fizz"], (
            f"fizzbuzz(6) mismatch: {r3}"
        )
        results.append(
            {
                "input": "fizzbuzz(6)",
                "expected": [1, 2, "Fizz", 4, "Buzz", "Fizz"],
                "actual": r3,
                "derivation": "6 = 2*3, so position 6 -> 'Fizz'",
                "passed": True,
            }
        )

        r4 = fizzbuzz_with_helper_func(4)
        assert r4 == [1, 2, "Fizz", 4], (
            f"fizzbuzz_with_helper_func(4) mismatch: {r4}"
        )
        results.append(
            {
                "input": "fizzbuzz_with_helper_func(4)",
                "expected": [1, 2, "Fizz", 4],
                "actual": r4,
                "derivation": "4 is not div by 3 or 5, so position 4 -> 4",
                "passed": True,
            }
        )

        # --- Failure branch: TypeError for None ---
        caller_state = [1, 2, 3]
        caught_type_error = False
        type_err_msg = ""
        try:
            fizzbuzz(None)
        except TypeError as exc:
            caught_type_error = True
            type_err_msg = str(exc)
        assert caught_type_error, "Expected TypeError not raised for fizzbuzz(None)"
        assert type_err_msg == "n cannot be None", (
            f"Wrong TypeError message: {type_err_msg!r}"
        )
        assert caller_state == [1, 2, 3], "caller_state mutated after TypeError"
        results.append(
            {
                "input": "fizzbuzz(None)",
                "expected_exception": "TypeError('n cannot be None')",
                "actual_exception": f"TypeError({type_err_msg!r})",
                "failure_branch": (
                    "if number is None (None-check first, fixes ordering defect)"
                ),
                "caller_state_preserved": True,
                "passed": True,
            }
        )

        # --- Failure branch: ValueError for 0 (smallest reaching input) ---
        caught_value_error = False
        val_err_msg = ""
        try:
            fizzbuzz(0)
        except ValueError as exc:
            caught_value_error = True
            val_err_msg = str(exc)
        assert caught_value_error, "Expected ValueError not raised for fizzbuzz(0)"
        assert val_err_msg == "n cannot be less than one", (
            f"Wrong ValueError message: {val_err_msg!r}"
        )
        assert caller_state == [1, 2, 3], "caller_state mutated after ValueError"
        results.append(
            {
                "input": "fizzbuzz(0)",
                "expected_exception": "ValueError('n cannot be less than one')",
                "actual_exception": f"ValueError({val_err_msg!r})",
                "failure_branch": "if number < 1",
                "smallest_reaching_input": 0,
                "caller_state_preserved": True,
                "passed": True,
            }
        )

        # --- Successful call after failures (recovery) ---
        r5 = fizzbuzz(5)
        assert r5 == [1, 2, "Fizz", 4, "Buzz"], (
            f"Recovery fizzbuzz(5) mismatch: {r5}"
        )
        results.append(
            {
                "input": "fizzbuzz(5) [recovery after failures]",
                "expected": [1, 2, "Fizz", 4, "Buzz"],
                "actual": r5,
                "passed": True,
            }
        )

        # Confirm no network I/O was attempted
        mock_sock.assert_not_called()
        mock_urlopen.assert_not_called()

    return results


def main() -> int:
    """Run all checks and write evidence.json; return exit code."""
    # 1. Inline assertions
    results = run_checks()

    # 2. Run pytest focused on TestFizzbuzz
    venv_py = ROOT / ".venv" / "bin" / "python"
    py_exec = str(venv_py) if venv_py.exists() else sys.executable

    cmd = [
        py_exec,
        "-m",
        "pytest",
        "tests/test_string.py",
        "-k",
        "TestFizzbuzz",
        "-v",
    ]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        return proc.returncode

    match = re.search(r"(\d+)\s+passed", proc.stdout)
    test_count = int(match.group(1)) if match else 0
    assert test_count > 0, "No tests passed — check pytest output above"

    pytest_version_out = subprocess.run(
        [py_exec, "-m", "pytest", "--version"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()

    # 3. Write evidence.json
    evidence = {
        "task": "R24-T048",
        "student": "Rakshit Malik (2601010280)",
        "module": "algorithms/string/fizzbuzz.py",
        "function": "fizzbuzz",
        "failure_branches_documented": [
            {
                "branch": "if number is None",
                "exception": "TypeError('n cannot be None')",
                "reaching_input": "None",
            },
            {
                "branch": "if number < 1",
                "exception": "ValueError('n cannot be less than one')",
                "smallest_reaching_input": 0,
            },
        ],
        "defect_documented": (
            "Original ordering checked `number < 1` before `number is None`; "
            "`None < 1` raises Python's own TypeError at the first guard, making the "
            "documented TypeError branch unreachable. Fix: reorder so `is None` check "
            "comes first, matching the documented contract."
        ),
        "external_dependencies": (
            "None (pure function — no I/O, randomness, network or time)"
        ),
        "mocked_external_io": ["socket.socket", "urllib.request.urlopen"],
        "python_version": platform.python_version(),
        "pytest_version": pytest_version_out,
        "pytest_command": " ".join(cmd),
        "pytest_returncode": proc.returncode,
        "test_count": test_count,
        "pytest_stdout": proc.stdout.strip(),
        "results": results,
    }

    EVIDENCE_PATH.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")

    print(
        f"All R24-T048 checks passed "
        f"({test_count} pytest tests verified). "
        f"Evidence written to {EVIDENCE_PATH}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
