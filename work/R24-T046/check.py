"""Focused check runner for R24-T046 (lowest_common_ancestor refactor)."""

from __future__ import annotations

import json
import platform
import re
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from algorithms.tree.bst_lowest_common_ancestor import (  # noqa: E402
    lowest_common_ancestor,
)
from algorithms.tree.tree import TreeNode  # noqa: E402

EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def before_lowest_common_ancestor(root, p, q):
    """Original implementation with non-monotonic chained comparisons."""
    while root:
        if p.val > root.val < q.val:
            root = root.right
        elif p.val < root.val > q.val:
            root = root.left
        else:
            return root
    return None


def run_checks() -> list[dict]:
    """Build BST fixture with keys 4, 2, 6, 1, 3, 5, 7 and run assertions."""
    # Build BST fixture
    #         4
    #       /   \
    #      2     6
    #     / \   / \
    #    1   3 5   7
    n1 = TreeNode(1)
    n3 = TreeNode(3)
    n5 = TreeNode(5)
    n7 = TreeNode(7)
    n2 = TreeNode(2, left=n1, right=n3)
    n6 = TreeNode(6, left=n5, right=n7)
    root = TreeNode(4, left=n2, right=n6)

    cases = [
        # Root-exercised cases (nodes split across root or root is an operand)
        {
            "description": "Cross-subtree opposite leaves (1, 7) splitting at root",
            "p_val": 1,
            "q_val": 7,
            "p_node": n1,
            "q_node": n7,
            "expected_val": 4,
            "expected_node": root,
            "category": "root",
        },
        {
            "description": "Cross-subtree intermediate nodes (2, 6) splitting at root",
            "p_val": 2,
            "q_val": 6,
            "p_node": n2,
            "q_node": n6,
            "expected_val": 4,
            "expected_node": root,
            "category": "root",
        },
        {
            "description": "Cross-subtree inner leaves (3, 5) splitting at root",
            "p_val": 3,
            "q_val": 5,
            "p_node": n3,
            "q_node": n5,
            "expected_val": 4,
            "expected_node": root,
            "category": "root",
        },
        {
            "description": "Root itself and right-subtree leaf (4, 5)",
            "p_val": 4,
            "q_val": 5,
            "p_node": root,
            "q_node": n5,
            "expected_val": 4,
            "expected_node": root,
            "category": "root",
        },
        # Leaf-exercised cases (leaf with itself or sibling leaves)
        {
            "description": "Leaf 1 with itself (descendant of itself)",
            "p_val": 1,
            "q_val": 1,
            "p_node": n1,
            "q_node": n1,
            "expected_val": 1,
            "expected_node": n1,
            "category": "leaf",
        },
        {
            "description": "Leaf 7 with itself (descendant of itself)",
            "p_val": 7,
            "q_val": 7,
            "p_node": n7,
            "q_node": n7,
            "expected_val": 7,
            "expected_node": n7,
            "category": "leaf",
        },
        {
            "description": "Leaf 3 with itself (descendant of itself)",
            "p_val": 3,
            "q_val": 3,
            "p_node": n3,
            "q_node": n3,
            "expected_val": 3,
            "expected_node": n3,
            "category": "leaf",
        },
        {
            "description": "Leaf 5 with itself (descendant of itself)",
            "p_val": 5,
            "q_val": 5,
            "p_node": n5,
            "q_node": n5,
            "expected_val": 5,
            "expected_node": n5,
            "category": "leaf",
        },
        # Subtree cases
        {
            "description": "Sibling leaves (1, 3) under left child 2",
            "p_val": 1,
            "q_val": 3,
            "p_node": n1,
            "q_node": n3,
            "expected_val": 2,
            "expected_node": n2,
            "category": "subtree",
        },
        {
            "description": "Sibling leaves (5, 7) under right child 6",
            "p_val": 5,
            "q_val": 7,
            "p_node": n5,
            "q_node": n7,
            "expected_val": 6,
            "expected_node": n6,
            "category": "subtree",
        },
    ]

    results = []

    # Mock external I/O to ensure purity
    with (
        patch("socket.socket") as mock_sock,
        patch("urllib.request.urlopen") as mock_urlopen,
    ):
        for c in cases:
            # Exercise refactored function
            actual = lowest_common_ancestor(root, c["p_node"], c["q_node"])
            assert actual is c["expected_node"], (
                f"LCA({c['p_val']}, {c['q_val']}) expected node {c['expected_val']}, "
                f"got {actual.val if actual else None}"
            )
            assert actual.val == c["expected_val"], (
                f"LCA value mismatch: expected {c['expected_val']}, got {actual.val}"
            )

            # Exercise original before-logic for exact semantic agreement
            before_res = before_lowest_common_ancestor(
                root, c["p_node"], c["q_node"]
            )
            assert before_res is actual, (
                f"Before/after disagreement on ({c['p_val']}, {c['q_val']}): "
                f"before={before_res.val if before_res else None}, "
                f"after={actual.val if actual else None}"
            )

            results.append(
                {
                    "description": c["description"],
                    "inputs": [c["p_val"], c["q_val"]],
                    "category": c["category"],
                    "expected_val": c["expected_val"],
                    "actual_val": actual.val,
                    "before_val": before_res.val,
                    "before_after_agreed": True,
                    "passed": True,
                }
            )

        # Edge case: empty tree
        empty_res = lowest_common_ancestor(None, n1, n2)
        assert empty_res is None, "Empty tree must return None"

        mock_sock.assert_not_called()
        mock_urlopen.assert_not_called()

    return results


def main() -> int:
    results = run_checks()

    # Determine Python executable with pytest
    venv_py = ROOT / ".venv" / "bin" / "python"
    py_exec = str(venv_py) if venv_py.exists() else sys.executable

    cmd = [
        py_exec,
        "-m",
        "pytest",
        "tests/test_tree.py",
        "-k",
        "TestBstLowestCommonAncestor",
    ]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        return proc.returncode

    match = re.search(r"(\d+)\s+passed", proc.stdout)
    test_count = int(match.group(1)) if match else 0
    assert test_count > 0, "No tests passed during focused test run!"

    pytest_version = subprocess.run(
        [py_exec, "-m", "pytest", "--version"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()

    evidence = {
        "task": "R24-T046",
        "student": "Rakshit Malik (2601010280)",
        "module": "algorithms/tree/bst_lowest_common_ancestor.py",
        "function": "lowest_common_ancestor",
        "refactored_operation": (
            "Subtree directional branching condition: replaced confusing "
            "non-monotonic chained comparisons (p.val > root.val < q.val and "
            "p.val < root.val > q.val) with explicit conjunctions "
            "(p.val > root.val and q.val > root.val for right, and "
            "p.val < root.val and q.val < root.val for left)."
        ),
        "external_dependencies": "None (pure tree traversal algorithm)",
        "mocked_external_io": ["socket.socket", "urllib.request.urlopen"],
        "python_version": platform.python_version(),
        "pytest_version": pytest_version,
        "pytest_command": " ".join(cmd),
        "pytest_returncode": proc.returncode,
        "test_count": test_count,
        "pytest_stdout": proc.stdout.strip(),
        "fixture_keys": [4, 2, 6, 1, 3, 5, 7],
        "cases": results,
        "before_after_all_agreed": True,
    }

    EVIDENCE_PATH.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(
        f"All R24-T046 checks passed ({test_count} tests verified). "
        f"Evidence written to {EVIDENCE_PATH}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
