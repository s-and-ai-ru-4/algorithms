"""Focused executable-documentation check runner for R24-T037 (bogo_sort)."""

from __future__ import annotations

import doctest
import importlib
import importlib.metadata
import importlib.util
import json
import platform
import random
import re
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from algorithms.sorting.bogo_sort import bogo_sort  # noqa: E402

bogo_sort_module = importlib.import_module("algorithms.sorting.bogo_sort")

EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def trace_decisive_transition() -> list[list[int]]:
    """Trace intermediate array states for [3, 1, 2] with random.seed(0)."""
    states: list[list[int]] = []
    real_shuffle = random.shuffle

    def recording_shuffle(seq: list[int]) -> None:
        real_shuffle(seq)
        states.append(list(seq))

    random.seed(0)
    data = [3, 1, 2]
    states.append(list(data))
    with patch.object(
        bogo_sort_module.random, "shuffle", side_effect=recording_shuffle
    ):
        result = bogo_sort(data)

    assert result == [1, 2, 3], f"Expected [1, 2, 3], got {result}"
    assert states == [[3, 1, 2], [3, 2, 1], [1, 2, 3]], (
        f"Unexpected state trace: {states}"
    )
    return states


def run_worked_example_checks() -> dict[str, object]:
    """Verify doctests, traced transition, and all required example inputs."""
    doc_result = doctest.testmod(bogo_sort_module)
    assert doc_result.attempted > 0, "Expected doctests in bogo_sort.py"
    assert doc_result.failed == 0, f"Doctest failures: {doc_result}"

    traced_states = trace_decisive_transition()

    random.seed(0)
    cases = [
        ("unordered", [3, 1, 2], [1, 2, 3]),
        ("duplicates", [2, 2, 1], [1, 2, 2]),
        ("already_ordered", [1, 2, 3], [1, 2, 3]),
        ("reversed", [3, 2, 1], [1, 2, 3]),
        ("smallest_empty", [], []),
        ("smallest_singleton", [1], [1]),
    ]
    results = []
    for label, raw, expected in cases:
        arr = list(raw)
        actual = bogo_sort(arr)
        assert actual is arr, f"{label}: expected in-place mutation"
        assert actual == expected, f"{label}: expected {expected}, got {actual}"
        results.append(
            {
                "case": label,
                "input": raw,
                "expected": expected,
                "actual": actual,
            }
        )

    return {
        "doctest": {
            "attempted": doc_result.attempted,
            "failed": doc_result.failed,
        },
        "traced_states_seed_0": traced_states,
        "cases": results,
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
        "tests/test_sorting.py",
        "-k",
        "test_bogo_sort",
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
    checks = run_worked_example_checks()
    native_summary = run_native_tests()

    evidence = {
        "task": "R24-T037",
        "module": "algorithms/sorting/bogo_sort.py",
        "function": "bogo_sort",
        "public_inputs": {"array": "list[int]"},
        "mutation_behavior": "sorts array in place via random.shuffle and returns it",
        "external_dependencies": "Python standard-library random.shuffle",
        "checks": checks,
        "native_tests": native_summary,
        "tool_versions": tool_versions(),
    }
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(
        f"R24-T037 passed: {checks['doctest']['attempted']} doctest(s), "
        f"{len(checks['cases'])} fixture cases, "
        f"{native_summary['passed_count']} native pytest test(s) passed."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
