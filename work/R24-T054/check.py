"""Focused invariant and property-based test runner for R24-T054 (josephus)."""

from __future__ import annotations

from collections import Counter
import json
import platform
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from algorithms.array.josephus import josephus

EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def main() -> int:
    # Anchor test
    anchor_input = [1, 2, 3, 4, 5, 6, 7, 8, 9]
    anchor_copy = list(anchor_input)
    anchor_expected = [3, 6, 9, 4, 8, 5, 2, 7, 1]
    anchor_actual = list(josephus(anchor_copy, 3))
    assert anchor_actual == anchor_expected, f"Anchor mismatch: {anchor_actual}"
    assert len(anchor_copy) == 0, "Source contract: items.pop empties input collection"

    # Neighbor test
    neighbor_input = [1, 2, 3, 4, 5]
    neighbor_expected = [2, 4, 1, 5, 3]
    neighbor_actual = list(josephus(list(neighbor_input), 2))
    assert neighbor_actual == neighbor_expected, f"Neighbor mismatch: {neighbor_actual}"
    assert Counter(neighbor_actual) == Counter(neighbor_input), "Multiplicities not preserved"

    # Repeatability test
    repeat_actual = list(josephus(list(neighbor_input), 2))
    assert repeat_actual == neighbor_actual, "Repeated call produced different output"

    # Generate 120 bounded valid cases with fixed seed
    rng = random.Random(42)
    sample_records = []
    for case_id in range(120):
        n = rng.randint(1, 30)
        skip = rng.randint(1, 15)
        raw_items = [rng.randint(-100, 100) for _ in range(n)]
        original = list(raw_items)

        res1 = list(josephus(list(raw_items), skip))
        res2 = list(josephus(list(raw_items), skip))

        # Invariant 1: Output is a permutation of inputs (preserves multiplicities)
        assert Counter(res1) == Counter(original), f"Case {case_id}: elements not preserved"
        # Invariant 2: Output length equals input length
        assert len(res1) == n, f"Case {case_id}: length mismatch"
        # Invariant 3: Deterministic / repeatable on fresh inputs
        assert res1 == res2, f"Case {case_id}: non-repeatable result"

        if case_id < 10:
            sample_records.append({
                "case_id": case_id,
                "input_length": n,
                "skip": skip,
                "items_sample": original[:5],
                "elimination_sample": res1[:5],
                "invariants_passed": True,
            })

    cmd = [
        sys.executable,
        "-m",
        "unittest",
        "tests/test_array.py",
        "-k",
        "TestJosephus",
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
        "task": "R24-T054",
        "module": "algorithms/array/josephus.py",
        "python_version": platform.python_version(),
        "runner_command": " ".join(cmd),
        "returncode": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
        "total_property_cases_checked": 120,
        "fixed_seed": 42,
        "invariants_verified": [
            "Output length equals input length",
            "Output preserves input multiset / multiplicity exactly",
            "Repeated runs with fresh identical input yield identical results",
            "In-place list mutation contract (items.pop) respected",
        ],
        "anchor_case": {
            "input": [1, 2, 3, 4, 5, 6, 7, 8, 9],
            "skip": 3,
            "expected": anchor_expected,
            "actual": anchor_actual,
            "passed": True,
        },
        "neighbor_case": {
            "input": [1, 2, 3, 4, 5],
            "skip": 2,
            "expected": neighbor_expected,
            "actual": neighbor_actual,
            "passed": True,
        },
        "sample_property_cases": sample_records,
    }
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"All R24-T054 checks passed. Evidence written to {EVIDENCE_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
