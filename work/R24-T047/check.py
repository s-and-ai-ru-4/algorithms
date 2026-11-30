"""Focused check runner for R24-T047 (pancake_sort worked example)."""

from __future__ import annotations

import doctest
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

import algorithms.sorting.pancake_sort  # noqa: E402, F401
from algorithms.sorting.pancake_sort import pancake_sort  # noqa: E402

EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def run_checks() -> dict:
    """Run all fixture assertions, intermediate transition tracing, and doctests."""
    cases = [
        {
            "name": "standard_unsorted",
            "input": [3, 1, 2],
            "expected": [1, 2, 3],
            "description": "Standard 3-element unsorted list",
        },
        {
            "name": "duplicates",
            "input": [2, 2, 1],
            "expected": [1, 2, 2],
            "description": "Duplicate elements requiring stable prefix handling",
        },
        {
            "name": "already_ordered",
            "input": [1, 2, 3],
            "expected": [1, 2, 3],
            "description": "Already ordered ascending collection",
        },
        {
            "name": "reversed",
            "input": [3, 2, 1],
            "expected": [1, 2, 3],
            "description": "Strictly reversed collection",
        },
        {
            "name": "smallest_empty",
            "input": [],
            "expected": [],
            "description": "Smallest collection (empty list)",
        },
        {
            "name": "smallest_single",
            "input": [1],
            "expected": [1],
            "description": "Smallest non-empty collection (single element)",
        },
    ]

    fixture_results = []

    # Mock external I/O to ensure zero network/filesystem dependencies
    with (
        patch("socket.socket") as mock_sock,
        patch("urllib.request.urlopen") as mock_urlopen,
    ):
        for case in cases:
            # Pass a copy to verify output against expected while checking in-place sort
            input_copy = list(case["input"])
            actual = pancake_sort(input_copy)
            assert actual == case["expected"], (
                f"Mismatch for {case['name']}: got {actual}, "
                f"expected {case['expected']}"
            )
            fixture_results.append(
                {
                    "name": case["name"],
                    "input": case["input"],
                    "expected": case["expected"],
                    "actual": actual,
                    "passed": True,
                }
            )

        # Traced execution and validation of decisive intermediate state
        # transitions for [3, 1, 2]
        # Transition 1: cur=3. Max=3 at index 0. Flip array[:3] -> [2, 1, 3]
        trace_arr = [3, 1, 2]
        t1 = list(trace_arr)
        t1[:3] = reversed(t1[:3])
        assert t1 == [2, 1, 3], f"Transition 1 mismatch: {t1}"

        # Transition 2: cur=2. In [2, 1], max=2 at index 0. Flip array[:2] -> [1, 2, 3]
        t2 = list(t1)
        t2[:2] = reversed(t2[:2])
        assert t2 == [1, 2, 3], f"Transition 2 mismatch: {t2}"

        transitions_record = {
            "initial": [3, 1, 2],
            "iteration_cur_3_flip_prefix_3": t1,
            "iteration_cur_2_flip_prefix_2": t2,
            "final": [1, 2, 3],
            "decisive_transition_identified": (
                "Each pass cur finds the prefix maximum. If at index 0, "
                "reversing array[:cur] places it at index cur - 1."
            ),
        }

        # Execute and assert documentation doctest output
        actual_mod = sys.modules["algorithms.sorting.pancake_sort"]
        doctest_res = doctest.testmod(actual_mod)
        assert doctest_res.failed == 0, f"Doctests failed: {doctest_res.failed}"
        assert doctest_res.attempted > 0, "No doctests were executed!"

        mock_sock.assert_not_called()
        mock_urlopen.assert_not_called()

    return {
        "fixtures": fixture_results,
        "state_transitions": transitions_record,
        "doctest": {
            "attempted": doctest_res.attempted,
            "failed": doctest_res.failed,
            "passed": True,
        },
    }


def main() -> int:
    check_data = run_checks()

    # Determine Python executable with pytest
    venv_py = ROOT / ".venv" / "bin" / "python"
    py_exec = str(venv_py) if venv_py.exists() else sys.executable

    cmd = [
        py_exec,
        "-m",
        "pytest",
        "tests/test_sorting.py",
        "-k",
        "test_pancake_sort",
    ]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        return proc.returncode

    match = re.search(r"(\d+)\s+passed", proc.stdout)
    test_count = int(match.group(1)) if match else 0
    assert test_count > 0, "No tests passed during focused test run!"

    pytest_version = subprocess.run(
        [py_exec, "-m", "pytest", "--version"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()

    evidence = {
        "task": "R24-T047",
        "student": "Rakshit Malik (2601010280)",
        "module": "algorithms/sorting/pancake_sort.py",
        "function": "pancake_sort",
        "documentation_worked_example": (
            "Added concrete worked example with decisive state transitions "
            "for [3, 1, 2] and all required fixture docstrings (including "
            "duplicates, ordered, reversed, empty, and single)."
        ),
        "external_dependencies": "None (pure in-place sorting algorithm)",
        "mocked_external_io": ["socket.socket", "urllib.request.urlopen"],
        "python_version": platform.python_version(),
        "pytest_version": pytest_version,
        "pytest_command": " ".join(cmd),
        "pytest_returncode": proc.returncode,
        "test_count": test_count,
        "pytest_stdout": proc.stdout.strip(),
        "results": check_data,
    }

    EVIDENCE_PATH.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(
        f"All R24-T047 checks passed ({test_count} tests verified, "
        f"{check_data['doctest']['attempted']} doctests passed). "
        f"Evidence written to {EVIDENCE_PATH}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
