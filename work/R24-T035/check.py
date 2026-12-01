"""Focused repeatability and isolation check runner for R24-T035 (Node)."""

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

from algorithms.data_structures.b_tree import BTree, Node  # noqa: E402

EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def snapshot_node(node: Node) -> dict[str, object]:
    """Return an observable snapshot of a Node instance."""
    return {
        "keys": list(node.keys),
        "children_count": len(node.children),
        "is_leaf": node.is_leaf,
        "repr": repr(node),
    }


def run_repeatability_checks() -> dict[str, object]:
    """Verify anchors, neighbor BTree(3), and isolated repeated runs."""
    # 1. Source anchors
    anchor_node = Node()
    assert anchor_node.keys == [], f"Expected [], got {anchor_node.keys}"
    assert anchor_node.children == [], f"Expected [], got {anchor_node.children}"
    assert anchor_node.is_leaf is True

    anchor_bt = BTree(2)
    assert anchor_bt.min_numbers_of_keys == 1
    assert anchor_bt.max_number_of_keys == 3
    assert anchor_bt.root.keys == []

    # 2. Neighboring supported input: BTree(3)
    bt_neighbor = BTree(3)
    for key in (20, 10, 30):
        bt_neighbor.insert_key(key)
    assert bt_neighbor.min_numbers_of_keys == 2
    assert bt_neighbor.max_number_of_keys == 5
    assert bt_neighbor.root.keys == [10, 20, 30]
    assert bt_neighbor.root.is_leaf is True
    assert bt_neighbor.traverse_tree() == [10, 20, 30]

    # 3. Run fixture twice in fresh isolated state, then after mutating another input
    run_1_node = Node()
    run_1_bt = BTree(2)
    snap_1 = snapshot_node(run_1_node)
    bt_1_keys = list(run_1_bt.root.keys)

    run_2_node = Node()
    run_2_bt = BTree(2)
    snap_2 = snapshot_node(run_2_node)
    bt_2_keys = list(run_2_bt.root.keys)

    # Intervening valid input mutations
    mutated_node = Node()
    mutated_node.keys.extend([7, 14])
    mutated_node.children.append(Node())
    mutated_bt = BTree(3)
    for key in (10, 20, 30, 40, 50, 60):
        mutated_bt.insert_key(key)
    assert mutated_node.is_leaf is False
    assert mutated_bt.root.is_leaf is False

    run_3_node = Node()
    run_3_bt = BTree(2)
    snap_3 = snapshot_node(run_3_node)
    bt_3_keys = list(run_3_bt.root.keys)

    expected_node = {
        "keys": [],
        "children_count": 0,
        "is_leaf": True,
        "repr": "<id_node: []>",
    }
    assert snap_1 == expected_node
    assert snap_2 == expected_node
    assert snap_3 == expected_node
    assert bt_1_keys == [] and bt_2_keys == [] and bt_3_keys == []
    assert run_1_node.keys is not run_3_node.keys
    assert run_1_node.children is not run_3_node.children

    return {
        "anchors": [
            {"call": "Node().keys", "expected": [], "actual": anchor_node.keys},
            {
                "call": "BTree(2).root.keys",
                "expected": [],
                "actual": anchor_bt.root.keys,
            },
        ],
        "neighbor": {
            "call": "BTree(3) after inserting [20, 10, 30]",
            "expected_root_keys": [10, 20, 30],
            "actual_root_keys": bt_neighbor.root.keys,
            "expected_traverse": [10, 20, 30],
            "actual_traverse": bt_neighbor.traverse_tree(),
        },
        "isolated_runs": {
            "run_1": snap_1,
            "run_2": snap_2,
            "intervening_mutation": snapshot_node(mutated_node),
            "run_3_after_mutation": snap_3,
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
        "tests/test_tree.py",
        "-k",
        "TestBTreeNodeDeterminism",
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
    checks = run_repeatability_checks()
    native_summary = run_native_tests()

    evidence = {
        "task": "R24-T035",
        "module": "algorithms/data_structures/b_tree.py",
        "symbol": "Node",
        "public_inputs": "Node() takes no arguments",
        "mutation_behavior": (
            "allocates fresh per-instance keys and children lists; "
            "no shared class/module state"
        ),
        "external_dependencies": "none (no time, randomness, network, UI, or I/O)",
        "checks": checks,
        "native_tests": native_summary,
        "tool_versions": tool_versions(),
    }
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(
        f"R24-T035 passed: 3 isolated runs verified, "
        f"{native_summary['passed_count']} native pytest test(s) passed."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
