"""Focused failure-path check runner for R24-T038 (has_alternative_bit)."""

from __future__ import annotations

import importlib.metadata
import importlib.util
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from algorithms.bit_manipulation.has_alternative_bit import (  # noqa: E402
    has_alternative_bit,
    has_alternative_bit_fast,
)

EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"
REJECTION_RETURN_LINE = 44
EMPTY_LOOP_RETURN_LINE = 48


def trace_executed_lines(number: int) -> tuple[bool, list[int]]:
    """Execute has_alternative_bit(number) and record executed line numbers."""
    executed: list[int] = []
    target_suffix = "has_alternative_bit.py"

    def tracer(frame: object, event: str, _arg: object) -> object:
        if event == "line" and frame.f_code.co_filename.endswith(target_suffix):
            executed.append(frame.f_lineno)
        return tracer

    old_tracer = sys.gettrace()
    sys.settrace(tracer)
    try:
        result = has_alternative_bit(number)
    finally:
        sys.settrace(old_tracer)
    return result, executed


def run_failure_path_checks() -> dict[str, object]:
    """Verify anchors, neighbor, traced rejection branch, and recovery."""
    # 1. Source anchors and derived neighboring input
    assert has_alternative_bit(5) is True
    assert has_alternative_bit(7) is False
    assert has_alternative_bit_fast(5) is True
    assert has_alternative_bit(6) is False  # 6 = 0b110, neighbor of 5 and 7

    # 2. Trace smallest positive input (3 = 0b11) and neighbor (6 = 0b110)
    res_3, lines_3 = trace_executed_lines(3)
    assert res_3 is False, f"Expected False for 3, got {res_3}"
    assert REJECTION_RETURN_LINE in lines_3, (
        f"Expected line {REJECTION_RETURN_LINE} in trace for 3, got {lines_3}"
    )

    res_6, lines_6 = trace_executed_lines(6)
    assert res_6 is False, f"Expected False for 6, got {res_6}"
    assert REJECTION_RETURN_LINE in lines_6, (
        f"Expected line {REJECTION_RETURN_LINE} in trace for 6, got {lines_6}"
    )

    # 3. Empty-loop total-contract branch (0 -> True at line 48)
    res_0, lines_0 = trace_executed_lines(0)
    assert res_0 is True, f"Expected True for 0, got {res_0}"
    assert EMPTY_LOOP_RETURN_LINE in lines_0, (
        f"Expected line {EMPTY_LOOP_RETURN_LINE} in trace for 0, got {lines_0}"
    )

    # 4. Caller-owned state intact & valid call succeeds after failure cases
    caller_state = {"inputs": [3, 6, 7, 5, 10]}
    expected_state = {"inputs": [3, 6, 7, 5, 10]}
    assert has_alternative_bit(caller_state["inputs"][0]) is False
    assert caller_state == expected_state
    assert has_alternative_bit(caller_state["inputs"][3]) is True
    assert has_alternative_bit(caller_state["inputs"][4]) is True

    return {
        "anchors": [
            {"call": "has_alternative_bit(5)", "expected": True, "actual": True},
            {"call": "has_alternative_bit(7)", "expected": False, "actual": False},
            {"call": "has_alternative_bit_fast(5)", "expected": True, "actual": True},
        ],
        "neighbor": {
            "call": "has_alternative_bit(6)",
            "expected": False,
            "actual": res_6,
            "traced_lines": lines_6,
        },
        "smallest_rejection_case": {
            "input": 3,
            "expected": False,
            "actual": res_3,
            "rejection_line": REJECTION_RETURN_LINE,
            "traced_lines": lines_3,
        },
        "empty_loop_case": {
            "input": 0,
            "expected": True,
            "actual": res_0,
            "fallback_line": EMPTY_LOOP_RETURN_LINE,
            "traced_lines": lines_0,
        },
        "post_failure_valid_call": {
            "call": "has_alternative_bit(5)",
            "expected": True,
            "actual": True,
        },
    }


def run_native_tests() -> dict[str, object]:
    """Run focused project tests via pytest and record command + test count."""
    venv_python = ROOT / ".venv" / "bin" / "python"
    py_exec = (
        str(venv_python)
        if importlib.util.find_spec("pytest") is None and venv_python.exists()
        else sys.executable
    )
    cmd = [
        py_exec,
        "-m",
        "pytest",
        "tests/test_bit_manipulation.py",
        "-k",
        "test_has_alternative_bit",
    ]
    proc = subprocess.run(
        cmd,
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    output = proc.stdout + "\n" + proc.stderr
    assert proc.returncode == 0, f"Native tests failed:\n{output}"
    match = re.search(r"(\d+)\s+passed", output)
    passed_count = int(match.group(1)) if match else 0
    assert passed_count > 0, f"Expected nonzero passed tests, got:\n{output}"
    return {
        "command": " ".join(cmd),
        "returncode": proc.returncode,
        "passed_count": passed_count,
    }


def tool_versions() -> dict[str, str]:
    """Collect Python and installed dev-tool versions."""
    versions: dict[str, str] = {"python": platform.python_version()}
    for pkg in ("pytest", "ruff", "mypy", "black"):
        try:
            versions[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            versions[pkg] = "not-installed"
    return versions


def main() -> int:
    checks = run_failure_path_checks()
    native_summary = run_native_tests()

    evidence = {
        "task": "R24-T038",
        "module": "algorithms/bit_manipulation/has_alternative_bit.py",
        "function": "has_alternative_bit",
        "public_inputs": {"number": "int (documented positive integer)"},
        "mutation_behavior": "pure (no mutation; integers are immutable)",
        "external_dependencies": "none",
        "checks": checks,
        "native_tests": native_summary,
        "tool_versions": tool_versions(),
    }
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(
        f"R24-T038 passed: rejection line {REJECTION_RETURN_LINE} traced, "
        f"post-failure valid call succeeded, "
        f"{native_summary['passed_count']} native pytest test(s) passed."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
