"""Focused cross-check runner for R24-T033 (length_longest_path)."""

from __future__ import annotations

import json
import platform
import subprocess
import sys
from pathlib import Path

from algorithms.stack.longest_abs_path import length_longest_path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_PATH = Path(__file__).resolve().parent / "evidence.json"


def reference_longest_path(input_str: str) -> int:
    """Independent path-reconstruction oracle (builds full paths, not length sums)."""
    if not input_str:
        return 0
    best = 0
    prefix_by_depth: dict[int, str] = {}
    for line in input_str.split("\n"):
        depth = 0
        while depth < len(line) and line[depth] == "\t":
            depth += 1
        name = line[depth:]
        full_path = name if depth == 0 else f"{prefix_by_depth[depth - 1]}/{name}"
        if "." in name:
            best = max(best, len(full_path))
        prefix_by_depth[depth] = full_path
    return best


SMALL_INPUTS = [
    "",
    "dir",
    "dir\n\tsubdir",
    "a.txt",
    "a.b",
    "dir\n\tfile.txt",
    "dir\n\tsubdir1\n\tsubdir2\n\t\tfile.ext",
    "dir\n\tsubdir1\n\t\tfile1.ext\n\tsubdir2\n\t\tsubsubdir2\n\t\t\tfile2.ext",
    "a\n\tb\n\t\tc.d\n\te.txt",
    "root\n\ta\n\t\tb\n\t\t\tno_ext\n\tc.py",
    "file1.txt\nfile2.jpeg",
    "a\n\tfile.txt\nb.longfilename",
    "d1\n\td2\n\t\tf1.c\nd3\n\tf2.c",
    "x\n\ty\n\t\tz\n\t\t\ta.b\n\tw\n\t\tverylongfilename.ext",
    "dir\n\tfile.tar.gz",
    "a\n\tb.txt\n\t\tc\n\t\t\td.txt",
    "a.b\n\tc.d",
    "folder\n\tsub\n\t\tdeep\n\t\t\ta\n\t\t\tb",
    "one\n\ttwo.txt\nthree\n\tfour\n\t\tfive.md",
    "p\n\tq.a\nr\n\ts.bc",
    "a\n\tb\n\t\tc\n\t\t\td\n\t\t\t\te.f",
    "dir with spaces\n\tmy file.txt",
]


def main() -> int:
    comparisons = []
    for sample in SMALL_INPUTS:
        expected = reference_longest_path(sample)
        actual = length_longest_path(sample)
        assert actual == expected, (
            f"Mismatch for {sample!r}: expected {expected}, got {actual}"
        )
        comparisons.append({"input": sample, "expected": expected, "actual": actual})

    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "tests/test_stack.py",
        "-k",
        "TestLongestAbsPath",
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
        "task": "R24-T033",
        "module": "algorithms/stack/longest_abs_path.py",
        "python_version": platform.python_version(),
        "pytest_version": pytest_version,
        "pytest_command": " ".join(cmd),
        "pytest_returncode": proc.returncode,
        "pytest_stdout": proc.stdout.strip(),
        "sample_count": len(comparisons),
        "comparisons": comparisons,
    }
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(
        f"All R24-T033 checks passed ({len(comparisons)} oracle cases). "
        f"Evidence written to {EVIDENCE_PATH}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
