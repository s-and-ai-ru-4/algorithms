"""Focused check runner for R24-T049 — tsp complexity experiment.

Usage:
    python3 work/R24-T049/check.py

Exits non-zero when any correctness assertion fails.
No pass/fail threshold depends on wall-clock speed; timing data is
recorded for reference only.

Algorithm complexity (from module docstring):
    Time:  O(2^n * n^2)   where n = number of cities (len(dist))
    Space: O(2^n * n)
"""

from __future__ import annotations

import json
import platform
import random
import re
import statistics
import subprocess
import sys
import time
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from algorithms.dynamic_programming.bitmask import tsp  # noqa: E402

EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

SEED = 42
REPS = 5


def _symmetric_dist(n: int, rng: random.Random) -> list[list[int]]:
    """Return a fresh n×n symmetric distance matrix (diagonal = 0)."""
    dist: list[list[int]] = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            w = rng.randint(1, 100)
            dist[i][j] = dist[j][i] = w
    return dist


def _brute_force_tsp(dist: list[list[int]]) -> int:
    """Exhaustive O((n-1)!) reference for small n (correctness oracle)."""
    import itertools

    n = len(dist)
    best = 10**18
    for perm in itertools.permutations(range(1, n)):
        tour = [0, *perm, 0]
        cost = sum(dist[tour[i]][tour[i + 1]] for i in range(n))
        if cost < best:
            best = cost
    return best


# ---------------------------------------------------------------------------
# Correctness checks
# ---------------------------------------------------------------------------


def run_correctness_checks() -> list[dict]:
    """Return a list of result dicts; raises AssertionError on failure."""
    results: list[dict] = []

    with (
        patch("socket.socket") as mock_sock,
        patch("urllib.request.urlopen") as mock_urlopen,
    ):
        # --- Fixture anchor (from docstring) ---
        dist_4a = [
            [0, 10, 15, 20],
            [10, 0, 35, 25],
            [15, 35, 0, 30],
            [20, 25, 30, 0],
        ]
        got = tsp(dist_4a)
        assert got == 80, f"fixture tsp(4-city-A) expected 80, got {got}"
        results.append(
            {
                "label": "fixture: tsp(4-city docstring example)",
                "input_n": 4,
                "expected": 80,
                "actual": got,
                "passed": True,
            }
        )

        # --- Neighbouring derived input: 5-city instance ---
        # dist[i][j] chosen so optimal tour 0→1→2→3→4→0 = 2+6+5+3+4 = 20
        # Verified independently by exhaustive enumeration over (4)! = 24 tours.
        dist_5 = [
            [0, 2, 9, 10, 4],
            [2, 0, 6, 4, 8],
            [9, 6, 0, 5, 7],
            [10, 4, 5, 0, 3],
            [4, 8, 7, 3, 0],
        ]
        expected_5 = _brute_force_tsp(dist_5)  # 20
        assert expected_5 == 20, (
            f"brute-force oracle for 5-city neighbour returned {expected_5}, "
            "expected 20 — matrix changed"
        )
        got5 = tsp(dist_5)
        assert got5 == expected_5, (
            f"derived tsp(5-city) expected {expected_5}, got {got5}"
        )
        results.append(
            {
                "label": "derived neighbour: tsp(5-city, optimal tour 0→1→2→3→4→0)",
                "derivation": (
                    "tour 0→1→2→3→4→0: "
                    "dist[0][1]+dist[1][2]+dist[2][3]+dist[3][4]+dist[4][0] "
                    "= 2+6+5+3+4 = 20; verified exhaustively over (5-1)!=24 tours."
                ),
                "input_n": 5,
                "expected": expected_5,
                "actual": got5,
                "passed": True,
            }
        )

        # --- Extra fixed correctness cases ---
        dist_3 = [[0, 1, 2], [1, 0, 3], [2, 3, 0]]
        got3 = tsp(dist_3)
        assert got3 == 6, f"tsp(3-city) expected 6, got {got3}"
        results.append(
            {
                "label": "tsp(3-city)",
                "input_n": 3,
                "expected": 6,
                "actual": got3,
                "passed": True,
            }
        )

        # Idempotency: calling tsp twice on the same matrix must give the same result
        got_again = tsp(dist_4a)
        assert got_again == 80, f"idempotency: second call returned {got_again}"
        # Input must not be mutated
        assert dist_4a[0] == [0, 10, 15, 20], "tsp mutated its input matrix"
        results.append(
            {
                "label": "idempotency + input isolation: tsp(4-city-A) called again",
                "expected": 80,
                "actual": got_again,
                "input_mutated": False,
                "passed": True,
            }
        )

        mock_sock.assert_not_called()
        mock_urlopen.assert_not_called()

    return results


# ---------------------------------------------------------------------------
# Complexity experiment
# ---------------------------------------------------------------------------


def run_scaling_experiment() -> dict:
    """Measure median wall-clock time for n=6, 8, 10 (5 reps each).

    Input-size variable: n = number of cities = len(dist).
    Worst-case claim (from module): O(2^n * n^2).
    Observation: ratios are compared to the theoretical 2^(n2-n1)*(n2/n1)^2
    factor, but no assertion gates on timing — correctness is asserted
    separately for each timed input.

    Strategy: startup, I/O and compilation overhead are excluded by
    - importing the module before timing starts
    - generating dist matrices before the timed loop
    - using time.perf_counter() around the bare tsp() call only
    - taking the median over REPS=5 repetitions with a fresh RNG per rep
      (same SEED for reproducibility)
    """
    sizes = [6, 8, 10]
    rows = []

    for n in sizes:
        medians_ns: list[float] = []
        correct_costs: list[float] = []
        # Pre-generate one fixed matrix per rep (fresh RNG each time, same seed)
        matrices: list[list[list[int]]] = []
        for rep in range(REPS):
            rng = random.Random(SEED + rep)
            matrices.append(_symmetric_dist(n, rng))

        for _rep, mat in enumerate(matrices):
            t0 = time.perf_counter()
            result = tsp(mat)
            t1 = time.perf_counter()
            medians_ns.append((t1 - t0) * 1e6)  # µs
            correct_costs.append(result)

        median_us = statistics.median(medians_ns)
        min_us = min(medians_ns)
        max_us = max(medians_ns)

        # Correctness: for each of the 5 reps, re-run with brute force and compare
        # (only feasible for n <= 10 on small matrices with values in [1,100])
        for idx, mat in enumerate(matrices):
            bf = _brute_force_tsp(mat)
            dp = int(correct_costs[idx])
            assert dp == bf, (
                f"n={n} rep={idx}: tsp={dp} but brute-force={bf} — correctness failure"
            )

        rows.append(
            {
                "n": n,
                "theoretical_states": (2**n) * n,
                "theoretical_ops_factor": f"2^{n} * {n}^2 = {(2**n) * n**2}",
                "reps": REPS,
                "median_us": round(median_us, 3),
                "min_us": round(min_us, 3),
                "max_us": round(max_us, 3),
                "all_reps_correct": True,
            }
        )

    # Compute observed ratio vs theoretical ratio between consecutive sizes
    ratio_rows = []
    for i in range(1, len(rows)):
        n1, n2 = rows[i - 1]["n"], rows[i]["n"]
        obs_ratio = (
            rows[i]["median_us"] / rows[i - 1]["median_us"]
            if rows[i - 1]["median_us"] > 0
            else None
        )
        theory_factor = (2 ** (n2 - n1)) * (n2 / n1) ** 2
        ratio_rows.append(
            {
                "n1": n1,
                "n2": n2,
                "observed_ratio": round(obs_ratio, 2) if obs_ratio else None,
                "theoretical_factor_O2n_n2": round(theory_factor, 2),
                "note": (
                    "Observed ratio reflects wall-clock overhead (Python "
                    "interpreter, memoisation hit rate). No pass/fail threshold."
                ),
            }
        )

    return {
        "input_size_variable": "n = len(dist) = number of cities",
        "complexity_claim": (
            "Time O(2^n * n^2), Space O(2^n * n) [from module docstring]"
        ),
        "distinguishing_note": (
            "Only the bare tsp() call is timed. Matrix construction, "
            "imports and correctness checks are outside the timed interval."
        ),
        "seed": SEED,
        "reps_per_size": REPS,
        "sizes": rows,
        "consecutive_ratios": ratio_rows,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> int:
    # 1. Correctness checks (exit non-zero on failure)
    correctness = run_correctness_checks()

    # 2. Scaling experiment (correctness asserted inside; timing data recorded)
    scaling = run_scaling_experiment()

    # 3. Run pytest focused on TestTsp
    venv_py = ROOT / ".venv" / "bin" / "python"
    py_exec = str(venv_py) if venv_py.exists() else sys.executable

    cmd = [
        py_exec,
        "-m",
        "pytest",
        "tests/test_community_algorithms.py",
        "-k",
        "TestTsp",
        "-v",
    ]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        return proc.returncode

    match = re.search(r"(\d+)\s+passed", proc.stdout)
    test_count = int(match.group(1)) if match else 0
    assert test_count > 0, "No pytest tests passed — check output above"

    pytest_version_out = subprocess.run(
        [py_exec, "-m", "pytest", "--version"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()

    # 4. Write evidence.json
    evidence = {
        "task": "R24-T049",
        "student": "Rakshit Malik (2601010280)",
        "module": "algorithms/dynamic_programming/bitmask.py",
        "function": "tsp",
        "public_inputs": "dist: list[list[float]] — n×n distance matrix",
        "return_type": "float — minimum Hamiltonian-cycle cost",
        "mutation_behavior": "Returns new float; does not mutate dist",
        "external_dependencies": (
            "None — pure function; no I/O, randomness, network or time"
        ),
        "mocked_external_io": ["socket.socket", "urllib.request.urlopen"],
        "python_version": platform.python_version(),
        "pytest_version": pytest_version_out,
        "pytest_command": " ".join(cmd),
        "pytest_returncode": proc.returncode,
        "test_count": test_count,
        "pytest_stdout": proc.stdout.strip(),
        "correctness_results": correctness,
        "scaling_experiment": scaling,
    }

    EVIDENCE_PATH.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE_PATH.write_text(
        json.dumps(evidence, indent=2) + "\n", encoding="utf-8"
    )

    print(
        f"All R24-T049 checks passed "
        f"({test_count} pytest tests). "
        f"Evidence → {EVIDENCE_PATH}"
    )
    for row in scaling["sizes"]:
        print(
            f"  n={row['n']:2d}: median={row['median_us']:.3f} µs "
            f"[{row['min_us']:.3f}–{row['max_us']:.3f}], "
            f"all_correct={row['all_reps_correct']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
