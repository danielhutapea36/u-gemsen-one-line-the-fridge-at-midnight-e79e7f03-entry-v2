#!/usr/bin/env python3
"""One Line: The Fridge at Midnight.

Writes a single-sentence, single-line entry about a midnight fridge raid
to the harness output file, then gates it: exactly one line, exactly one
sentence, at most 280 characters.

The output path honours, in order:
  1. a positional command-line argument (an output file path), or
     --output <path> / --output=<path>
  2. the MAKEFUN_OUTPUT_DIR environment variable (<dir>/entry.txt)
  3. the default /output/entry.txt

Only the Python standard library is used; no network, no secrets.
"""

import os
import re
import sys

LINE = (
    "At midnight the fridge light clicks on like a stage light, "
    "the leftovers take their bow, and I eat standing up so the "
    "calories can't find a chair."
)

MAX_CHARS = 280
OUTPUT_FILENAME = "entry.txt"
DEFAULT_OUTPUT_DIR = "/output"

_SENTENCE_END = re.compile(r"[.!?]")


def resolve_output_path(argv):
    """Pick the output file path from argv, the environment, or the default."""
    args = list(argv)
    for flag in ("--output", "-o"):
        if flag in args:
            idx = args.index(flag)
            if idx + 1 < len(args):
                return args[idx + 1]
    for arg in args:
        if arg.startswith("--output="):
            return arg.split("=", 1)[1]
    positional = [a for a in args if not a.startswith("-")]
    if positional:
        return positional[0]
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    return os.path.join(output_dir, OUTPUT_FILENAME)


def count_sentences(text):
    """Count sentence-terminating punctuation marks in the text."""
    return len(_SENTENCE_END.findall(text))


def check_line(line):
    """Gate the entry line: one line, one sentence, within the char cap."""
    if not line:
        raise ValueError("entry line is empty")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be exactly one line")
    if count_sentences(line) != 1:
        raise ValueError(
            "entry must be exactly one sentence, found "
            f"{count_sentences(line)} sentence terminators"
        )
    if not line.endswith("."):
        raise ValueError("entry sentence must end with a full stop")
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(line)} chars, over the {MAX_CHARS} cap"
        )
    return True


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    check_line(LINE)
    path = resolve_output_path(argv)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(LINE + "\n")
    # Round-trip check: what landed on disk must be exactly the gated line.
    with open(path, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written != LINE + "\n":
        raise ValueError(f"round-trip mismatch in {path}: {written!r}")
    if written.splitlines() != [LINE]:
        raise ValueError(f"{path} does not contain exactly one line")
    print(f"Wrote {len(LINE)}-char entry to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
