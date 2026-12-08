"""Translate a source string to a YAML document."""

import yaml
from pyparsing import ParseBaseException

from .evaluator import evaluate
from .parser import parse


class TranslationError(ValueError):
    """Report an invalid source document."""


def translate(source):
    """Parse and evaluate source, then serialize its value as YAML."""
    try:
        value = evaluate(parse(source))
        return yaml.safe_dump(value, allow_unicode=True, sort_keys=False)
    except ParseBaseException as error:
        message = f"syntax error at line {error.lineno}, column {error.col}"
        raise TranslationError(f"{message}: {error.msg}") from error
    except ValueError as error:
        raise TranslationError(str(error)) from error
