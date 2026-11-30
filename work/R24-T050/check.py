"""Focused mutation-resistant test runner for R24-T050 (topological_sort)."""

from __future__ import annotations

from collections import defaultdict, deque
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from algorithms.graph.topological_sort_bfs import topological_sort

EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def mutant_lifo_topological_sort(vertices: int, edges: list[tuple[int, int]]) -> list[int]:
    """Plausible one-line mutant: uses queue.pop() (LIFO stack) instead of queue.popleft() (FIFO BFS)."""
    graph = defaultdict(list)
    in_degree = [0] * vertices
    for u, v in edges:
        graph[u].append(v)
        in_degree[v] += 1
    queue = deque()
    for i in range(vertices):
        if in_degree[i] == 0:
            queue.append(i)
    sorted_order = []
    processed = 0
    while queue:
        # MUTANT: .pop() instead of .popleft()
        node = queue.pop()
        sorted_order.append(node)
        processed += 1
        for neighbor in graph[node]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
    if processed != vertices:
        raise ValueError("Cycle detected, topological sort failed")
    return sorted_order


def mutant_missing_decrement(vertices: int, edges: list[tuple[int, int]]) -> list[int]:
    """Plausible one-line mutant: omits in_degree decrement or decrements 0 instead of 1."""
    graph = defaultdict(list)
    in_degree = [0] * vertices
    for u, v in edges:
        graph[u].append(v)
        in_degree[v] += 1
    queue = deque()
    for i in range(vertices):
        if in_degree[i] == 0:
            queue.append(i)
    sorted_order = []
    processed = 0
    while queue:
        node = queue.popleft()
        sorted_order.append(node)
        processed += 1
        for neighbor in graph[node]:
            # MUTANT: in_degree[neighbor] is not decremented
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
    if processed != vertices:
        raise ValueError("Cycle detected, topological sort failed")
    return sorted_order


def main() -> int:
    # 1. Invariant & contract verification on original
    # Smallest supported collection:
    assert topological_sort(0, []) == [], "Failed on 0 vertices"
    assert topological_sort(1, []) == [0], "Failed on 1 vertex"

    # Multiplicity & order preservation
    edges1 = [(0, 1), (1, 2)]
    edges_copy = list(edges1)
    res1 = topological_sort(3, edges_copy)
    assert res1 == [0, 1, 2], f"Expected [0, 1, 2], got {res1}"
    assert edges_copy == edges1, "Caller input edges mutated!"

    # 2. Test input that differentiates original from mutant_lifo:
    # vertices: 3, edges: [(0, 2), (1, 2)]
    # Initial queue: [0, 1]
    # Original BFS (popleft): processes 0 then 1 -> [0, 1, 2]
    # Mutant LIFO (pop): processes 1 then 0 -> [1, 0, 2]
    differentiating_input = (3, [(0, 2), (1, 2)])
    expected_order = [0, 1, 2]

    original_res = topological_sort(*differentiating_input)
    assert original_res == expected_order, f"Original failed: {original_res}"

    mutant_res = mutant_lifo_topological_sort(*differentiating_input)
    assert mutant_res != expected_order, "Mutant unexpectedly passed!"
    assert mutant_res == [1, 0, 2], f"Unexpected mutant behavior: {mutant_res}"

    # 3. Secondary mutant test: missing in_degree decrement
    # For a linear graph (0 -> 1 -> 2), original succeeds with [0, 1, 2].
    # Mutant cannot process downstream nodes because in_degree never reaches 0,
    # causing cycle detection to trigger and fail.
    mutant_dec_killed = False
    try:
        mutant_missing_decrement(3, [(0, 1), (1, 2)])
    except ValueError:
        mutant_dec_killed = True
    assert mutant_dec_killed, "Mutant with missing in_degree decrement was not killed!"

    # Run project unit tests
    cmd = [
        sys.executable,
        "-m",
        "unittest",
        "tests/test_graph.py",
        "-k",
        "TestTopologicalSort",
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
        "task": "R24-T050",
        "module": "algorithms/graph/topological_sort_bfs.py",
        "python_version": platform.python_version(),
        "runner_command": " ".join(cmd),
        "returncode": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
        "mutation_analysis": {
            "mutant_description": "Altering queue.popleft() (FIFO) to queue.pop() (LIFO stack)",
            "differentiating_input": {"vertices": 3, "edges": [(0, 2), (1, 2)]},
            "expected_output": expected_order,
            "original_output": original_res,
            "original_passed": True,
            "mutant_output": mutant_res,
            "mutant_failed_as_expected": True,
        },
        "secondary_mutant": {
            "mutant_description": "Omitting in_degree[neighbor] -= 1 decrement",
            "mutant_killed_by_regression": mutant_dec_killed,
        },
        "invariants_verified": [
            "Empty graph supported with 0 vertices returning []",
            "Single vertex supported returning [0]",
            "Vertex multiplicities and full permutation preserved",
            "Source contract: caller input edge list is not mutated",
        ],
    }
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"All R24-T050 checks passed. Evidence written to {EVIDENCE_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
