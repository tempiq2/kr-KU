"""End-to-end assertions for three configuration domains."""

from pathlib import Path
import unittest

import yaml

from src.translator import translate


class ExamplesTests(unittest.TestCase):
    """Ensure documented examples produce the intended YAML values."""

    def example(self, name):
        """Translate one fixture and load the resulting YAML."""
        path = Path("examples") / f"{name}.conf"
        return yaml.safe_load(translate(path.read_text(encoding="utf-8")))

    def test_server(self):
        result = self.example("server")
        self.assertEqual(result["server"]["port"], 1040)
        self.assertEqual(result["server"]["workers"], 4)

    def test_geometry(self):
        result = self.example("geometry")
        self.assertEqual(result["square"]["area"], 9)
        self.assertEqual(result["circle"]["radius"], 4)

    def test_warehouse(self):
        result = self.example("warehouse")
        self.assertEqual(result["inventory"]["available"], 7)
        self.assertEqual(result["delivery"]["days"], 5)
