#!/usr/bin/env python3
"""One Line: The Fridge at Midnight.

Writes one line -- the funniest line about opening the fridge at
midnight -- to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt
when set).

Python 3, standard library only, deterministic, no network, no secrets.
"""

import hashlib
import os

# The midnight raid, built in two beats:
#   SETUP -- the fridge light clicks on like a stage light and the
#            leftovers take their bow: the kitchen becomes a theatre,
#            so the raid reads as a performance, not a snack.
#   TWIST -- the eater stands, so the calories can't find a chair:
#            the old "standing up doesn't count" excuse, literalised
#            into furniture. The chair is the joke's surprise.
SETUP = (
    "At midnight the fridge light clicks on like a stage light, "
    "the leftovers take their bow, and I eat standing up"
)
TWIST = "so the calories can't find a chair."

LINE = " ".join([SETUP, TWIST])

MAX_CHARS = 280


def check_gate(text):
    """Return a list of gate failures (empty when the text passes)."""
    failures = []
    if not text or not text.strip():
        failures.append("empty or whitespace-only")
    if len(text) != len(text.strip()):
        failures.append("leading/trailing whitespace")
    if "\n" in text or "\r" in text:
        failures.append("not a single line")
    if len(text) > MAX_CHARS:
        failures.append("over %d characters (%d)" % (MAX_CHARS, len(text)))
    if text.count(".") != 1 or not text.endswith("."):
        failures.append("not a single sentence")
    return failures


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = os.path.join(out_dir, "entry.txt")

    failures = check_gate(LINE)
    if failures:
        raise SystemExit("gate failed before write: " + "; ".join(failures))

    os.makedirs(out_dir, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(LINE)

    with open(path, "rb") as fh:
        raw = fh.read()
    text = raw.decode("utf-8")

    failures = check_gate(text)
    if failures:
        raise SystemExit("gate failed after write: " + "; ".join(failures))

    print("wrote %s (%d chars, %d words)" % (path, len(text), len(text.split())))
    print("sha256 %s" % hashlib.sha256(raw).hexdigest())
    print(text)


if __name__ == "__main__":
    main()
