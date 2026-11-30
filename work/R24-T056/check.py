
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "work" / "R24-T056"

COMMAND = [
    sys.executable,
    "-m",
    "pytest",
    "-v",
    "tests/test_is_subtree.py",
]


def run(command):
    return subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


def main():
    EVIDENCE.mkdir(parents=True, exist_ok=True)

    python_version = run([sys.executable, "--version"])
    pytest_version = run([sys.executable, "-m", "pytest", "--version"])

    print("Running:", " ".join(COMMAND))
    result = run(COMMAND)

    output = result.stdout + result.stderr
    print(output, end="")

    actual_results = run([
        sys.executable,
        "-c",
        """
import json
from algorithms.tree.is_subtree import is_subtree
from algorithms.tree.tree import TreeNode

big = TreeNode(10, TreeNode(5, TreeNode(2), TreeNode(7)), TreeNode(15))
small = TreeNode(5, TreeNode(2), TreeNode(7))

different_big = TreeNode(10, TreeNode(5, TreeNode(2), TreeNode(8)))
different_small = TreeNode(5, TreeNode(2), TreeNode(7))

results = [
    is_subtree(TreeNode(1), TreeNode(1)),
    is_subtree(big, small),
    is_subtree(different_big, different_small),
]

print(json.dumps(results))
""",
    ])

    if actual_results.returncode != 0:
        print(actual_results.stderr)
        return 1

    actual = json.loads(actual_results.stdout)

    expected = [True, True, False]

    record = {
        "command": " ".join(COMMAND),
        "python_version": python_version.stdout.strip(),
        "pytest_version": pytest_version.stdout.strip(),
        "inputs": [
            "Same node: TreeNode(1)",
            "Matching subtree: 5 with children 2 and 7",
            "Same root value but different structure",
        ],
        "expected_results": expected,
        "actual_results": actual,
        "actual_test_count": 3,
        "pytest_exit_code": result.returncode,
        "stdout": output,
    }

    (EVIDENCE / "evidence.json").write_text(
        json.dumps(record, indent=4) + "\n"
    )

    if result.returncode != 0 or actual != expected:
        print("Focused checks FAILED.")
        return 1

    print("Actual results:", actual)
    print("Focused checks PASSED: 3/3")
    return 0


if __name__ == "__main__":
    sys.exit(main())
