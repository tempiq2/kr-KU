"""Additional syntax and semantic error tests."""

import unittest

import yaml

from src.translator import TranslationError, translate


class ErrorTests(unittest.TestCase):
    """Exercise malformed source, scopes and YAML-compatible names."""

    def test_malformed_inputs(self):
        examples = (
            "{a=0b}", "{a=0b101", "{a=0b1, b=0b0}",
            "var x := 0b1 {a=#(x)}", "{a=0b1} {b=0b0}",
            "{_bad=0b1}", "#(1 / 2)", "#(pow(1, 2, 3))",
            "{a=0b1;}", "0b102", "var a := 0b1; var b := ;",
        )
        for source in examples:
            with self.subTest(source=source):
                with self.assertRaisesRegex(TranslationError, "syntax error"):
                    translate(source)

    def test_redeclaration_and_unknown_names(self):
        examples = (
            "var a := 0b1; var a := 0b0; {x=0b1}",
            "var a := #(a); {x=0b1}",
            "{deep={x=#(missing)}}",
        )
        for source in examples:
            with self.subTest(source=source):
                with self.assertRaises(TranslationError):
                    translate(source)

    def test_yaml_special_keys_stay_strings(self):
        output = translate("{yes=0b1 no=0b10 null=0b11}")
        self.assertEqual(yaml.safe_load(output), {"yes": 1, "no": 2, "null": 3})

    def test_negative_and_fractional_results(self):
        result = yaml.safe_load(translate("{a=#(1 - 2) b=#(sqrt(2))}"))
        self.assertEqual(result["a"], -1)
        self.assertAlmostEqual(result["b"], 2 ** 0.5)

    def test_complex_number_rejected(self):
        source = "#(pow(0 - 1, sqrt(2)))"
        with self.assertRaisesRegex(TranslationError, "complex"):
            translate(source)

    def test_dictionary_inside_constant_is_nested(self):
        source = "var cfg := {outer={inner=0b11}}; {a=#(cfg)}"
        result = yaml.safe_load(translate(source))
        self.assertEqual(result, {"a": {"outer": {"inner": 3}}})
