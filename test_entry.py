#!/usr/bin/env python3
"""Tests for the One Line: The Fridge at Midnight entry.

Covers the gate in main.py and the exact entry line:
exactly one line, exactly one sentence, at most 280 characters,
the exact expected content, and determinism across runs.
"""

import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import main

EXPECTED_LINE = (
    "At midnight the fridge light clicks on like a stage light, "
    "the leftovers take their bow, and I eat standing up so the "
    "calories can't find a chair."
)


class TestEntryLine(unittest.TestCase):
    def test_exact_content(self):
        self.assertEqual(main.LINE, EXPECTED_LINE)

    def test_char_count(self):
        self.assertEqual(len(main.LINE), 146)
        self.assertLessEqual(len(main.LINE), main.MAX_CHARS)

    def test_exactly_one_line(self):
        self.assertNotIn("\n", main.LINE)
        self.assertNotIn("\r", main.LINE)
        self.assertEqual(main.LINE.splitlines(), [main.LINE])

    def test_exactly_one_sentence(self):
        self.assertEqual(main.count_sentences(main.LINE), 1)
        self.assertTrue(main.LINE.endswith("."))

    def test_gate_accepts_the_line(self):
        self.assertTrue(main.check_line(main.LINE))

    def test_gate_rejects_two_sentences(self):
        with self.assertRaises(ValueError):
            main.check_line("One sentence. Two sentences.")

    def test_gate_rejects_two_lines(self):
        with self.assertRaises(ValueError):
            main.check_line("First line.\nSecond line.")

    def test_gate_rejects_overlong_line(self):
        with self.assertRaises(ValueError):
            main.check_line("x" * 281 + ".")

    def test_gate_rejects_empty_line(self):
        with self.assertRaises(ValueError):
            main.check_line("")

    def test_gate_rejects_no_full_stop(self):
        with self.assertRaises(ValueError):
            main.check_line("At midnight the fridge light clicks on")


class TestEntryOutput(unittest.TestCase):
    def run_main(self, *args, env=None):
        run_env = dict(os.environ)
        run_env.pop("MAKEFUN_OUTPUT_DIR", None)
        if env:
            run_env.update(env)
        return subprocess.run(
            [sys.executable, "main.py", *args],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            env=run_env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_writes_exact_line_to_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = os.path.join(tmp, "entry.txt")
            result = self.run_main(target)
            self.assertEqual(result.returncode, 0, result.stderr)
            with open(target, encoding="utf-8") as handle:
                content = handle.read()
            self.assertEqual(content, EXPECTED_LINE + "\n")
            self.assertEqual(content.splitlines(), [EXPECTED_LINE])

    def test_honours_makefun_output_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_main(
                env={"MAKEFUN_OUTPUT_DIR": tmp}
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            target = os.path.join(tmp, "entry.txt")
            with open(target, encoding="utf-8") as handle:
                self.assertEqual(handle.read(), EXPECTED_LINE + "\n")

    def test_honours_output_flag_form(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = os.path.join(tmp, "entry.txt")
            result = self.run_main(f"--output={target}")
            self.assertEqual(result.returncode, 0, result.stderr)
            with open(target, encoding="utf-8") as handle:
                self.assertEqual(handle.read(), EXPECTED_LINE + "\n")

    def test_deterministic_across_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = os.path.join(tmp, "first.txt")
            second = os.path.join(tmp, "second.txt")
            self.assertEqual(self.run_main(first).returncode, 0)
            self.assertEqual(self.run_main(second).returncode, 0)
            with open(first, encoding="utf-8") as handle:
                first_content = handle.read()
            with open(second, encoding="utf-8") as handle:
                second_content = handle.read()
            self.assertEqual(first_content, second_content)
            self.assertEqual(first_content, EXPECTED_LINE + "\n")


if __name__ == "__main__":
    unittest.main(verbosity=2)
