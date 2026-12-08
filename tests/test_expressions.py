"""Tests for constants, arithmetic, functions and semantic errors."""

import unittest

from pyparsing import ParseBaseException

from src.evaluator import EvaluationError, evaluate
from src.parser import parse


def translate(source):
    """Parse and evaluate a source string."""
    return evaluate(parse(source))


class ExpressionTests(unittest.TestCase):
    """Exercise all expression and constant constructs."""

    def test_constants_and_binary_addition(self):
        source = "var size := 0b101; {limit = #(size + 1)}"
        self.assertEqual(translate(source), {"limit": 6})

    def test_subtraction_and_grouping(self):
        self.assertEqual(translate("#(10 - (3 + 2))"), 5)
        self.assertEqual(translate("#(10 - 3 - 2)"), 5)

    def test_sqrt_and_pow(self):
        source = "{a = #(sqrt(0b1001)) b = #(pow(0b10, 0b11))}"
        self.assertEqual(translate(source), {"a": 3, "b": 8})

    def test_nested_functions_and_float(self):
        self.assertAlmostEqual(translate("#(sqrt(pow(2, 3)))"), 8 ** 0.5)

    def test_nested_wrapped_expression(self):
        self.assertEqual(translate("#(1 + #(2 - 1))"), 2)

    def test_dictionary_constant(self):
        source = "var item := {n=0b10}; {one = #(item)}"
        self.assertEqual(translate(source), {"one": {"n": 2}})

    def test_declarations_only(self):
        self.assertEqual(translate("var A := 0b10;"), {"A": 2})

    def test_undefined_and_forward_reference(self):
        for source in ("#(x + 1)", "var a := #(b); var b := 0b1; #(a)"):
            with self.subTest(source=source):
                with self.assertRaisesRegex(EvaluationError, "undefined"):
                    translate(source)

    def test_duplicate_constant(self):
        source = "var a := 0b1; var a := 0b10; #(a)"
        with self.assertRaisesRegex(EvaluationError, "duplicate constant"):
            translate(source)

    def test_invalid_arithmetic_type(self):
        with self.assertRaisesRegex(EvaluationError, "must be a number"):
            translate("var x := {}; #(x + 1)")

    def test_invalid_sqrt(self):
        with self.assertRaisesRegex(EvaluationError, "nonnegative"):
            translate("#(sqrt(1 - 2))")

    def test_invalid_pow(self):
        with self.assertRaisesRegex(EvaluationError, "invalid pow"):
            translate("#(pow(0, 0 - 1))")

    def test_invalid_syntax_and_arity(self):
        for source in ("#(1 * 2)", "#(pow(1))", "#(sqrt(1,2))", ""):
            with self.subTest(source=source):
                with self.assertRaises(ParseBaseException):
                    translate(source)
