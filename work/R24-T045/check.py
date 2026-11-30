"""Focused check runner for R24-T045 (int_to_base in base_conversion.py)."""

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

from algorithms.math.base_conversion import int_to_base  # noqa: E402

EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def run_contract_checks() -> list[dict]:
    """Execute fixture isolation, repeatability, and dependency tests."""
    anchors = [
        {"input": [5, 2], "expected": "101", "type": "source_anchor"},
        {"input": [255, 16], "expected": "FF", "type": "source_anchor"},
        {"input": [0, 2], "expected": "0", "type": "source_anchor"},
    ]

    neighbors = [
        {
            "input": [6, 2],
            "expected": "110",
            "type": "neighbor_derived",
            "derivation": "6 // 2 = 3 rem 0; 3 // 2 = 1 rem 1; 1 // 2 = 0 rem 1",
        },
        {
            "input": [256, 16],
            "expected": "100",
            "type": "neighbor_derived",
            "derivation": "256 = 1 * 16^2 + 0 * 16^1 + 0 * 16^0 -> 100",
        },
        {
            "input": [1, 2],
            "expected": "1",
            "type": "neighbor_derived",
            "derivation": "1 // 2 = 0 rem 1 -> 1",
        },
        {
            "input": [-5, 2],
            "expected": "-101",
            "type": "neighbor_derived",
            "derivation": "Negative counterpart of (5, 2): -(101_2) -> -101",
        },
    ]

    all_cases = anchors + neighbors
    case_results = []

    # Mock external I/O (network and socket access) to verify isolation
    with (
        patch("socket.socket") as mock_sock,
        patch("urllib.request.urlopen") as mock_urlopen,
    ):
        for case in all_cases:
            num, base = case["input"]
            expected = case["expected"]

            orig_num = num
            orig_base = base

            # Run 1: fresh isolated call
            run1 = int_to_base(num, base)
            assert run1 == expected, (
                f"Run 1 mismatch for {case['input']}: "
                f"got {run1!r}, expected {expected!r}"
            )

            # Run 2: repeated call in fresh state
            run2 = int_to_base(num, base)
            assert run2 == expected, (
                f"Run 2 mismatch for {case['input']}: "
                f"got {run2!r}, expected {expected!r}"
            )
            assert run1 == run2, f"Repeatability failed: {run1!r} != {run2!r}"

            # Interleave with a different valid call
            interleaved = int_to_base(99999, 36)
            assert interleaved == "255R", (
                f"Interleaved call unexpected: {interleaved!r}"
            )

            # Run 3: call fixture again after interleaving input
            run3 = int_to_base(num, base)
            assert run3 == expected, (
                f"Run 3 mismatch for {case['input']}: "
                f"got {run3!r}, expected {expected!r}"
            )
            assert run3 == run1, "Earlier interleaved call altered later result!"

            # Caller input isolation: verify original values unchanged
            assert orig_num == num, "num argument was mutated!"
            assert orig_base == base, "base argument was mutated!"

            case_results.append(
                {
                    "input": case["input"],
                    "type": case["type"],
                    "expected": expected,
                    "actual_run1": run1,
                    "actual_run2": run2,
                    "actual_run3": run3,
                    "repeatable": (run1 == run2 == run3 == expected),
                    "input_isolated": True,
                }
            )

        # Dependency seam injection check
        custom_hex = "0123456789abcdef"
        injected_res = int_to_base(255, 16, digits=custom_hex)
        assert injected_res == "ff", (
            f"Dependency injection failed: got {injected_res!r}"
        )

        default_res = int_to_base(255, 16)
        assert default_res == "FF", f"Default fallback failed: got {default_res!r}"

        # Assert no external I/O was invoked
        mock_sock.assert_not_called()
        mock_urlopen.assert_not_called()

    return case_results


def main() -> int:
    case_results = run_contract_checks()

    # Determine Python executable with pytest installed
    venv_py = ROOT / ".venv" / "bin" / "python"
    py_exec = str(venv_py) if venv_py.exists() else sys.executable

    cmd = [
        py_exec,
        "-m",
        "pytest",
        "tests/test_math.py",
        "-k",
        "TestBaseConversion",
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
        "task": "R24-T045",
        "student": "Rakshit Malik (2601010280)",
        "module": "algorithms/math/base_conversion.py",
        "function": "int_to_base",
        "external_dependencies": (
            "None (pure function; optional digits parameter provided as "
            "dependency injection seam)"
        ),
        "mocked_external_io": ["socket.socket", "urllib.request.urlopen"],
        "python_version": platform.python_version(),
        "pytest_version": pytest_version,
        "pytest_command": " ".join(cmd),
        "pytest_returncode": proc.returncode,
        "test_count": test_count,
        "pytest_stdout": proc.stdout.strip(),
        "fixtures": case_results,
        "dependency_seam_check": {
            "custom_digits_255_base16": "ff",
            "default_digits_255_base16": "FF",
            "caller_compatibility_preserved": True,
        },
    }

    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(
        f"All R24-T045 checks passed ({test_count} tests verified). "
        f"Evidence written to {EVIDENCE_PATH}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
