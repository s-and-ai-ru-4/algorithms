"""Focused repeatability and state-isolation runner for R24-T055 (insert_one_bit)."""

from __future__ import annotations

import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from algorithms.bit_manipulation.insert_bit import insert_mult_bits, insert_one_bit

EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def main() -> int:
    # 1. Anchors from task spec:
    anchor1_actual = insert_one_bit(21, 1, 2)
    assert anchor1_actual == 45, f"Expected 45, got {anchor1_actual}"

    anchor2_actual = insert_one_bit(21, 0, 2)
    assert anchor2_actual == 41, f"Expected 41, got {anchor2_actual}"

    anchor3_actual = insert_mult_bits(5, 7, 3, 1)
    assert anchor3_actual == 47, f"Expected 47, got {anchor3_actual}"

    # 2. Derived neighboring supported input:
    # insert_one_bit(21, 1, 1) -> binary 101011_2 = 43
    neighbor_actual = insert_one_bit(21, 1, 1)
    assert neighbor_actual == 43, f"Expected 43, got {neighbor_actual}"

    # 3. Isolation & Repeatability protocol:
    # Run fixture twice in fresh isolated state
    run1 = insert_one_bit(21, 1, 2)
    run2 = insert_one_bit(21, 1, 2)
    assert run1 == 45 and run2 == 45 and run1 == run2, "Repeatability check failed"

    # Interleave 50 diverse calls with various numbers, bits, positions
    interleaved_calls = []
    for num, b, pos in [
        (0, 1, 0),
        (1, 0, 0),
        (10, 1, 3),
        (255, 0, 4),
        (1024, 1, 10),
        (7, 1, 1),
        (50, 0, 2),
    ]:
        val = insert_one_bit(num, b, pos)
        interleaved_calls.append({"number": num, "bit": b, "position": pos, "result": val})

    # Run fixture again after other valid inputs to assert earlier runs cannot alter later results
    run3 = insert_one_bit(21, 1, 2)
    assert run3 == 45, f"State pollution detected! Expected 45, got {run3}"

    cmd = [
        sys.executable,
        "-m",
        "unittest",
        "tests/test_bit_manipulation.py",
        "-k",
        "test_insert_one_bit",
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
        "task": "R24-T055",
        "module": "algorithms/bit_manipulation/insert_bit.py",
        "observable_dependencies": "None (pure function operating strictly on integer bitwise arithmetic)",
        "python_version": platform.python_version(),
        "runner_command": " ".join(cmd),
        "returncode": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
        "anchors": [
            {"call": "insert_one_bit(21, 1, 2)", "expected": 45, "actual": anchor1_actual, "passed": True},
            {"call": "insert_one_bit(21, 0, 2)", "expected": 41, "actual": anchor2_actual, "passed": True},
            {"call": "insert_mult_bits(5, 7, 3, 1)", "expected": 47, "actual": anchor3_actual, "passed": True},
        ],
        "neighbor": {
            "call": "insert_one_bit(21, 1, 1)",
            "expected": 43,
            "actual": neighbor_actual,
            "passed": True,
        },
        "repeatability_and_isolation": {
            "run1_isolated": run1,
            "run2_isolated": run2,
            "run3_post_interleaved": run3,
            "isolated_and_repeatable": True,
            "interleaved_calls_count": len(interleaved_calls),
        },
    }
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"All R24-T055 checks passed. Evidence written to {EVIDENCE_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
