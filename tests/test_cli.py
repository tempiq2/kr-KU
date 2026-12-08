"""End-to-end tests of input and output file options."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml


class CliTests(unittest.TestCase):
    """Run the CLI in a separate Python process."""

    def setUp(self):
        """Create isolated input and output locations."""
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "source.conf"
        self.target = self.root / "result.yaml"

    def run_cli(self, *options):
        """Run the project module and capture the result."""
        cmd = [sys.executable, "-m", "src", *map(str, options)]
        return subprocess.run(cmd, text=True, capture_output=True, check=False)

    def test_file_to_yaml(self):
        self.source.write_text("var x := 0b11; {n = #(x + 1)}")
        result = self.run_cli("-i", self.source, "-o", self.target)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(yaml.safe_load(self.target.read_text()), {"n": 4})

    def test_bad_source_does_not_overwrite_output(self):
        self.source.write_text("{a = 0b12}")
        self.target.write_text("keep me")
        result = self.run_cli("-i", self.source, "-o", self.target)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("syntax error", result.stderr)
        self.assertIn("line 1", result.stderr)
        self.assertEqual(self.target.read_text(), "keep me")

    def test_semantic_error(self):
        self.source.write_text("{n = #(unknown)}")
        result = self.run_cli("--input", self.source, "--output", self.target)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("undefined constant", result.stderr)
        self.assertFalse(self.target.exists())

    def test_missing_input(self):
        result = self.run_cli("-i", self.source, "-o", self.target)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Error:", result.stderr)

    def test_same_input_and_output(self):
        self.source.write_text("0b10")
        result = self.run_cli("-i", self.source, "-o", self.source)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("different", result.stderr)
        self.assertEqual(self.source.read_text(), "0b10")

    def test_missing_option(self):
        result = self.run_cli("-i", self.source)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--output", result.stderr)
