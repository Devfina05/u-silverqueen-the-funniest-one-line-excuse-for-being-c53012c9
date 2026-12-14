#!/usr/bin/env python3
"""Two-run determinism and gate check for the entry.

Runs main.py twice into separate temporary output directories and
asserts both entry.txt files are byte-identical, valid UTF-8, a single
line of 1-140 characters, and not only whitespace.
"""

import hashlib
import os
import subprocess
import sys
import tempfile


def run_once(out_dir: str) -> bytes:
    env = dict(os.environ, MAKEFUN_OUTPUT_DIR=out_dir)
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run(
        [sys.executable, "-P", "-s", os.path.join(here, "main.py"), "--verify"],
        check=True,
        env=env,
        capture_output=True,
        text=True,
    )
    with open(os.path.join(out_dir, "entry.txt"), "rb") as fh:
        return fh.read()


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        first = run_once(os.path.join(tmp, "run1"))
        second = run_once(os.path.join(tmp, "run2"))

    if first != second:
        raise SystemExit("FAIL: two runs produced different bytes")

    text = first.decode("utf-8")
    line = text[:-1] if text.endswith("\n") else text
    if "\n" in line or "\r" in line:
        raise SystemExit("FAIL: entry is not a single line")
    if not 1 <= len(line) <= 140:
        raise SystemExit(f"FAIL: entry is {len(line)} chars, gate is 1-140")
    if not line.strip():
        raise SystemExit("FAIL: entry is only whitespace")

    print(line)
    print(f"OK: {len(line)} chars, {len(first)} bytes, sha256 {hashlib.sha256(first).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
