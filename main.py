#!/usr/bin/env python3
"""The Dog Bowl Security Detail.

Writes one sendable, funny excuse for being late to entry.txt.
The line gives a concrete ETA, a believable domestic cause, and a dry
final image, all in a single glanceable sentence.
"""

import hashlib
import os
import sys

MAX_CHARS = 140
# SHA-256 of the exact bytes written to entry.txt (LINE + "\n", UTF-8).
# Pinning it makes any accidental edit to the entry fail loudly in
# --verify mode instead of silently changing the submitted line.
EXPECTED_SHA256 = (
    "0aa183cb9fd42357ddfc2552face1f51e5b876c121ff55dc08d2910e100474a0"
)

LINE = (
    "Sorry, 10 minutes behind \u2014 my toddler hid my keys in the dog's bowl, "
    "and the dog is sitting in it like security."
)


def output_path() -> str:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(out_dir, "entry.txt")


def validate(line: str) -> None:
    """Gate checks for the one-line entry, mirroring the kit rules."""
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(
            f"entry must be 1-{MAX_CHARS} characters, got {len(line)}"
        )
    if not line.strip():
        raise ValueError("entry must not be only whitespace")
    if line != line.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if "\t" in line or "  " in line:
        raise ValueError("entry must use single spaces, no tabs")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        raise ValueError("entry must not contain control characters")
    # Must round-trip cleanly as UTF-8 (the em dash is multi-byte, so
    # byte length legitimately exceeds character length).
    if line.encode("utf-8").decode("utf-8") != line:
        raise ValueError("entry must round-trip as UTF-8")


def encode_entry(line: str) -> bytes:
    """Validate, then encode as the exact bytes written to entry.txt."""
    validate(line)
    return (line + "\n").encode("utf-8")


def verify_written(path: str, data: bytes) -> None:
    """Re-read entry.txt and assert it matches the entry byte-for-byte."""
    with open(path, "rb") as fh:
        written = fh.read()
    assert written == data, "verify failed: written bytes differ from entry"
    assert written.endswith(b"\n") and not written.endswith(b"\n\n"), (
        "verify failed: entry.txt must end with exactly one newline"
    )
    text = written.decode("utf-8")  # raises if not valid UTF-8
    assert text == LINE + "\n", "verify failed: round-trip text differs"
    validate(text.rstrip("\n"))
    digest = hashlib.sha256(written).hexdigest()
    assert digest == EXPECTED_SHA256, (
        f"verify failed: sha256 {digest} != expected {EXPECTED_SHA256}"
    )
    print(
        f"verified {path}: {len(LINE)} chars, {len(data)} bytes, "
        f"sha256 {digest}"
    )


def main(argv: list[str]) -> int:
    unknown = [arg for arg in argv if arg != "--verify"]
    if unknown:
        print(f"usage: main.py [--verify] (unknown: {unknown})", file=sys.stderr)
        return 2
    data = encode_entry(LINE)
    path = output_path()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)

    if "--verify" in argv:
        verify_written(path, data)

    print(LINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
