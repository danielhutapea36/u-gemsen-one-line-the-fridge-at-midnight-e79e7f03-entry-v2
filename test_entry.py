#!/usr/bin/env python3
"""Tests for the midnight fridge one-liner entry (stdlib unittest)."""

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "main.py")

EXPECTED = (
    "At midnight the fridge light clicks on like a stage light, "
    "the leftovers take their bow, and I eat standing up "
    "so the calories can't find a chair."
)


def run_entry(out_dir):
    env = dict(os.environ)
    env["MAKEFUN_OUTPUT_DIR"] = out_dir
    result = subprocess.run(
        [sys.executable, "-P", "-s", MAIN],
        env=env, capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0, result.stderr
    with open(os.path.join(out_dir, "entry.txt"), "rb") as fh:
        return fh.read()


class TestEntry(unittest.TestCase):
    def test_determinism(self):
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            self.assertEqual(run_entry(d1), run_entry(d2))

    def test_gate(self):
        with tempfile.TemporaryDirectory() as d:
            raw = run_entry(d)
            text = raw.decode("utf-8")  # valid UTF-8
            self.assertEqual(text, EXPECTED)
            self.assertTrue(1 <= len(text) <= 280)
            self.assertTrue(text.strip())
            self.assertNotIn("\n", text)
            self.assertNotIn("\r", text)
            self.assertEqual(text.count("."), 1)
            self.assertTrue(text.endswith("."))

    def test_output_path_respected(self):
        with tempfile.TemporaryDirectory() as d:
            sub = os.path.join(d, "custom-out")
            raw = run_entry(sub)
            self.assertTrue(os.path.isfile(os.path.join(sub, "entry.txt")))
            self.assertEqual(raw.decode("utf-8"), EXPECTED)


if __name__ == "__main__":
    unittest.main()
