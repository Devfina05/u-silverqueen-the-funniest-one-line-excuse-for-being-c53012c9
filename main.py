#!/usr/bin/env python3
"""The Dog Bowl Security Detail.

Writes one sendable, funny excuse for being late to entry.txt.
The line gives a concrete ETA, a believable domestic cause, and a dry
final image, all in a single glanceable sentence.
"""

import os
import sys

LINE = (
    "Sorry, 10 minutes behind \u2014 my toddler hid my keys in the dog's bowl, "
    "and the dog is sitting in it like security."
)


def output_path() -> str:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(out_dir, "entry.txt")


def validate(line: str) -> None:
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not 1 <= len(line) <= 140:
        raise ValueError(f"entry must be 1-140 characters, got {len(line)}")
    if not line.strip():
        raise ValueError("entry must not be only whitespace")


def main(argv: list[str]) -> int:
    validate(LINE)
    path = output_path()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    data = (LINE + "\n").encode("utf-8")
    with open(path, "wb") as fh:
        fh.write(data)

    if "--verify" in argv:
        with open(path, "rb") as fh:
            written = fh.read()
        if written != data:
            raise ValueError("verify failed: written bytes differ from entry")
        text = written.decode("utf-8")
        if text != LINE + "\n":
            raise ValueError("verify failed: round-trip text differs")
        validate(text.rstrip("\n"))
        print(f"verified {path}: {len(LINE)} chars, {len(data)} bytes")

    print(LINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
