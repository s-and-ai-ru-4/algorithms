"""Focused refactoring verification runner for R24-T036 (TreeNode)."""

from __future__ import annotations

import importlib.metadata
import importlib.util
import json
import platform
import re
import subprocess
import sys
from dataclasses import fields
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from algorithms.common.tree_node import TreeNode  # noqa: E402

EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def run_contract_checks() -> dict[str, object]:
    """Verify source anchors, neighboring node, and leaf-status readability."""
    # 1. Source anchors
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    assert root.val == 1
    assert root.left is not None and root.left.val == 2
    assert root.right is not None and root.right.val == 3

    # 2. Neighboring supported input: single left child (right=None) & default
    left_only = TreeNode(1, TreeNode(2))
    assert left_only.val == 1
    assert left_only.left == TreeNode(2)
    assert left_only.right is None

    default_node = TreeNode()
    assert default_node.val == 0
    assert default_node.left is None
    assert default_node.right is None

    # 3. Dataclass contract preserved (equality, repr, fields)
    root_copy = TreeNode(1, TreeNode(2), TreeNode(3))
    assert root == root_copy
    assert [f.name for f in fields(TreeNode)] == ["val", "left", "right"]
    expected_repr = (
        "TreeNode(val=1, left=TreeNode(val=2, left=None, right=None), "
        "right=TreeNode(val=3, left=None, right=None))"
    )
    assert repr(root) == expected_repr

    # 4. Clarified state calculation: is_leaf
    assert root.is_leaf is False
    assert root.left.is_leaf is True
    assert root.right.is_leaf is True
    assert left_only.is_leaf is False
    assert left_only.left is not None and left_only.left.is_leaf is True
    assert default_node.is_leaf is True

    return {
        "anchors": [
            {"expr": "root.left.val", "expected": 2, "actual": root.left.val},
            {"expr": "root.right.val", "expected": 3, "actual": root.right.val},
        ],
        "neighbor": {
            "expr": "TreeNode(1, TreeNode(2))",
            "val": left_only.val,
            "left_val": left_only.left.val,
            "right": left_only.right,
            "is_leaf": left_only.is_leaf,
        },
        "refactored_operation": {
            "name": "TreeNode.is_leaf",
            "root_is_leaf": root.is_leaf,
            "left_is_leaf": root.left.is_leaf,
            "default_is_leaf": default_node.is_leaf,
        },
        "dataclass_fields": [f.name for f in fields(TreeNode)],
        "repr": repr(root),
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
        "TestCommonTreeNode",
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
    checks = run_contract_checks()
    native_summary = run_native_tests()

    evidence = {
        "task": "R24-T036",
        "module": "algorithms/common/tree_node.py",
        "symbol": "TreeNode",
        "clarified_state": (
            "TreeNode.is_leaf (self.left is None and self.right is None)"
        ),
        "public_inputs": {
            "val": "int = 0",
            "left": "TreeNode | None = None",
            "right": "TreeNode | None = None",
        },
        "mutation_behavior": (
            "mutable dataclass fields; no side effects in __init__ or is_leaf"
        ),
        "external_dependencies": "none",
        "checks": checks,
        "native_tests": native_summary,
        "tool_versions": tool_versions(),
    }
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(
        f"R24-T036 passed: TreeNode contract & is_leaf verified, "
        f"{native_summary['passed_count']} native pytest test(s) passed."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
