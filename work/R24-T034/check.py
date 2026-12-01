"""Focused invariant check runner for R24-T034 (get_bit)."""

from __future__ import annotations

import importlib.metadata
import importlib.util
import json
import platform
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from algorithms.bit_manipulation import bit_operation  # noqa: E402

EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"
SEED = 2026034
GENERATED_CASES = 120


def verify_get_bit_invariant(module: object) -> dict[str, object]:
    """Verify anchor, neighboring, and 120+ deterministic property cases."""
    get_bit = module.get_bit
    set_bit = module.set_bit

    # 1. Source anchors and derived neighboring input
    anchor_results = [
        {"call": "get_bit(22, 2)", "expected": 1, "actual": int(get_bit(22, 2))},
        {"call": "get_bit(22, 3)", "expected": 0, "actual": int(get_bit(22, 3))},
        {"call": "set_bit(22, 3)", "expected": 30, "actual": int(set_bit(22, 3))},
        {
            "call": "get_bit(22, 4)",
            "expected": 1,
            "actual": int(get_bit(22, 4)),
            "note": "derived neighbor: 22 = 10110_2, bit 4 is 1",
        },
    ]
    for item in anchor_results:
        assert item["actual"] == item["expected"], f"Anchor mismatch: {item}"

    # 2. Small readable cases + deterministic bounded domain cases (position >= 0)
    rng = random.Random(SEED)
    cases: list[tuple[int, int]] = [(0, 0), (1, 0), (22, 2), (22, 3), (22, 4)]
    cases.extend(
        (rng.randint(-10_000, 10_000), rng.randint(0, 30))
        for _ in range(GENERATED_CASES)
    )

    sample_records: list[dict[str, object]] = []
    for index, (number, position) in enumerate(cases):
        expected = (number >> position) & 1
        actual_first = get_bit(number, position)
        actual_second = get_bit(int(number), int(position))
        assert actual_first == expected, (
            f"Invariant failed for {(number, position)}: "
            f"expected {expected}, got {actual_first}"
        )
        assert actual_first == actual_second, (
            f"Repeatability failed for {(number, position)}: "
            f"{actual_first} != {actual_second}"
        )
        assert get_bit(set_bit(number, position), position) == 1, (
            f"set_bit/get_bit round-trip failed for {(number, position)}"
        )
        if index < 10:
            sample_records.append(
                {
                    "number": number,
                    "position": position,
                    "expected": expected,
                    "actual": int(actual_first),
                    "repeated_actual": int(actual_second),
                }
            )

    return {
        "anchors": anchor_results,
        "seed": SEED,
        "total_cases": len(cases),
        "sample_cases": sample_records,
    }


def verify_broken_copy_fails() -> dict[str, object]:
    """Deliberately break get_bit in a temporary copy and confirm checks fail."""
    source_path = ROOT / "algorithms" / "bit_manipulation" / "bit_operation.py"
    source_text = source_path.read_text(encoding="utf-8")
    broken_text = source_text.replace(
        "return (number & (1 << position)) != 0",
        "return (number & (1 << position)) == 0",
        1,
    )
    assert broken_text != source_text, "Failed to inject mutation into temporary copy"

    with tempfile.TemporaryDirectory() as tmpdir:
        broken_file = Path(tmpdir) / "bit_operation_broken.py"
        broken_file.write_text(broken_text, encoding="utf-8")
        spec = importlib.util.spec_from_file_location(
            "bit_operation_broken", broken_file
        )
        assert spec is not None and spec.loader is not None
        broken_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(broken_mod)

        try:
            verify_get_bit_invariant(broken_mod)
        except AssertionError as exc:
            return {
                "mutated_return": "return (number & (1 << position)) == 0",
                "failed_as_expected": True,
                "failure_message": str(exc),
            }
        raise AssertionError(
            "Broken temporary copy unexpectedly passed invariant checks!"
        )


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
        "test_get_bit",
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
    invariant_summary = verify_get_bit_invariant(bit_operation)
    mutation_control = verify_broken_copy_fails()
    native_summary = run_native_tests()

    evidence = {
        "task": "R24-T034",
        "module": "algorithms/bit_manipulation/bit_operation.py",
        "function": "get_bit",
        "public_inputs": {"number": "int", "position": "int (>= 0)"},
        "mutation_behavior": "pure (no mutation; integers are immutable)",
        "external_dependencies": "none",
        "invariant_summary": invariant_summary,
        "negative_control": mutation_control,
        "native_tests": native_summary,
        "tool_versions": tool_versions(),
    }
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(
        f"R24-T034 passed: {invariant_summary['total_cases']} invariant cases, "
        f"broken-copy negative control caught, "
        f"{native_summary['passed_count']} native pytest test(s) passed."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
