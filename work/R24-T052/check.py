"""Focused boundary check runner for R24-T052 (planting_trees)."""

from __future__ import annotations

import json
import math
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from algorithms.dynamic_programming.planting_trees import planting_trees

EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def main() -> int:
    boundary_cases = [
        {
            "description": "Anchor from task spec",
            "trees": [0, 1, 10, 10],
            "length": 10,
            "width": 1,
            "expected": 2.414213562373095,
            "category": "anchor",
        },
        {
            "description": "Neighboring supported boundary input",
            "trees": [0, 0, 10, 10],
            "length": 10,
            "width": 1,
            "expected": 2.0,
            "category": "neighbor_boundary",
        },
        {
            "description": "Zero width boundary",
            "trees": [0, 1, 10, 10],
            "length": 10,
            "width": 0,
            "expected": 1.0,
            "category": "boundary_zero_width",
        },
        {
            "description": "Zero length boundary",
            "trees": [0, 0, 0, 0],
            "length": 0,
            "width": 1,
            "expected": 2.0,
            "category": "boundary_zero_length",
        },
        {
            "description": "Six-tree anchor",
            "trees": [0, 3, 5, 5, 6, 9],
            "length": 10,
            "width": 1,
            "expected": 9.28538328578604,
            "category": "interior_six_trees",
        },
    ]

    results = []
    for case in boundary_cases:
        input_copy = list(case["trees"])
        actual = planting_trees(input_copy, case["length"], case["width"])
        assert math.isclose(actual, case["expected"], abs_tol=1e-6), (
            f"planting_trees({case['trees']}, {case['length']}, {case['width']}) "
            f"returned {actual}, expected {case['expected']}"
        )
        assert input_copy == case["trees"], "planting_trees mutated input list!"
        results.append({
            "description": case["description"],
            "trees": case["trees"],
            "length": case["length"],
            "width": case["width"],
            "expected": case["expected"],
            "actual": actual,
            "category": case["category"],
            "passed": True,
        })

    cmd = [
        sys.executable,
        "-m",
        "unittest",
        "tests/test_dynamic_programming.py",
        "-k",
        "TestPlantingTrees",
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
        "task": "R24-T052",
        "module": "algorithms/dynamic_programming/planting_trees.py",
        "python_version": platform.python_version(),
        "runner_command": " ".join(cmd),
        "returncode": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
        "boundary_cases": results,
    }
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"All R24-T052 checks passed. Evidence written to {EVIDENCE_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
