"""Focused complexity/scaling runner for R24-T029 (last_occurrence)."""

from __future__ import annotations

import json
import math
import platform
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

from algorithms.searching.last_occurrence import last_occurrence

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def count_probes(array: list[int], query: int) -> int:
    """Count binary-search iterations for last_occurrence without altering it."""
    steps = 0
    low, high = 0, len(array) - 1
    while low <= high:
        steps += 1
        mid = (high + low) // 2
        if (array[mid] == query and mid == len(array) - 1) or (
            array[mid] == query and array[mid + 1] > query
        ):
            return steps
        if array[mid] <= query:
            low = mid + 1
        else:
            high = mid - 1
    return steps


def make_sorted_input(n: int, seed: int) -> tuple[list[int], int, int]:
    """Generate a fresh sorted list of size n, query, and expected index."""
    rng = random.Random(seed)
    arr = sorted(rng.randint(0, max(1, n // 4)) for _ in range(n))
    query = arr[rng.randrange(n)]
    expected = len(arr) - 1 - arr[::-1].index(query)
    return arr, query, expected


def main() -> int:
    anchors = [
        {"array": [1, 2, 2, 2, 3, 4], "query": 2, "expected": 3},
        {"array": [1, 2, 3, 4, 5], "query": 6, "expected": -1},
        {"array": [1, 2, 2, 2, 3, 4], "query": 3, "expected": 4},
    ]
    for case in anchors:
        actual = last_occurrence(case["array"], case["query"])
        assert actual == case["expected"], (
            f"Anchor mismatch for {case}: got {actual}"
        )

    sizes = [1_000, 10_000, 100_000]
    repetitions = 5
    measurements = []

    for n in sizes:
        timings_ns: list[int] = []
        probe_counts: list[int] = []
        for rep in range(repetitions):
            arr, query, expected = make_sorted_input(n, seed=2026 + n + rep)
            start_ns = time.perf_counter_ns()
            actual = last_occurrence(arr, query)
            elapsed_ns = time.perf_counter_ns() - start_ns

            # Correctness and probe-count checks happen outside the timed interval.
            assert actual == expected, (
                f"n={n}, rep={rep}: expected {expected}, got {actual}"
            )
            probes = count_probes(arr, query)
            max_expected_probes = math.floor(math.log2(n)) + 1
            assert probes <= max_expected_probes, (
                f"n={n}: probes={probes} > {max_expected_probes}"
            )
            timings_ns.append(elapsed_ns)
            probe_counts.append(probes)

        measurements.append(
            {
                "n": n,
                "repetitions": repetitions,
                "median_ns": statistics.median(timings_ns),
                "range_ns": [min(timings_ns), max(timings_ns)],
                "median_probes": statistics.median(probe_counts),
                "range_probes": [min(probe_counts), max(probe_counts)],
                "all_correct": True,
            }
        )

    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "tests/test_searching.py",
        "-k",
        "last_occurrence",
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
        "task": "R24-T029",
        "module": "algorithms/searching/last_occurrence.py",
        "input_size_variable": "n = len(array)",
        "python_version": platform.python_version(),
        "pytest_version": pytest_version,
        "pytest_command": " ".join(cmd),
        "pytest_returncode": proc.returncode,
        "pytest_stdout": proc.stdout.strip(),
        "anchors": anchors,
        "scaling_measurements": measurements,
    }
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"All R24-T029 checks passed. Evidence written to {EVIDENCE_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
