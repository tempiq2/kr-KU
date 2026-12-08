"""Unit tests for literals and dictionary nesting."""

import unittest

from pyparsing import ParseBaseException

from src.evaluator import EvaluationError, evaluate
from src.parser import parse


class LiteralTests(unittest.TestCase):
    """Check source grammar and dictionary semantics."""

    def test_binary_number(self):
        self.assertEqual(evaluate(parse("0B101")), 5)

    def test_nested_dictionary(self):
        data = evaluate(parse("{server={port=0b100} empty={}}"))
        self.assertEqual(data, {"server": {"port": 4}, "empty": {}})

    def test_duplicate_key(self):
        with self.assertRaisesRegex(EvaluationError, "duplicate key"):
            evaluate(parse("{a=0b1 a=0b0}"))

    def test_invalid_name(self):
        with self.assertRaises(ParseBaseException):
            parse("{bad1=0b1}")

    def test_decimal_literal_is_invalid(self):
        with self.assertRaises(ParseBaseException):
            parse("{a=1}")

    def test_incomplete_binary_is_invalid(self):
        with self.assertRaises(ParseBaseException):
            parse("0b102")
