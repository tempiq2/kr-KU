"""Evaluate constant declarations and expressions without using eval()."""

import math

from .nodes import Call, Dictionary, Number, Operation, Program, Reference

ZERO = 0
EXPECTED_POW_ARGS = 2


class EvaluationError(ValueError):
    """Report a semantic problem in the source document."""


def error_at(node, message):
    """Raise a semantic error with a source location."""
    raise EvaluationError(f"line {node.line}, column {node.column}: {message}")


def evaluate(node, constants=None):
    """Evaluate a syntax node using the current constant environment."""
    env = {} if constants is None else constants
    if isinstance(node, Program):
        return evaluate_program(node)
    if isinstance(node, Number):
        return node.value
    if isinstance(node, Dictionary):
        return evaluate_dictionary(node, env)
    if isinstance(node, Reference):
        return resolve_reference(node, env)
    if isinstance(node, Operation):
        return evaluate_operation(node, env)
    if isinstance(node, Call):
        return evaluate_call(node, env)
    raise EvaluationError("unknown syntax node")


def evaluate_program(program):
    """Evaluate declarations in order, then the document root."""
    constants = {}
    for declaration in program.declarations:
        if declaration.name in constants:
            error_at(declaration, f"duplicate constant {declaration.name!r}")
        constants[declaration.name] = evaluate(declaration.value, constants)
    if program.value is None:
        return constants
    return evaluate(program.value, constants)


def evaluate_dictionary(node, constants):
    """Evaluate a dictionary, rejecting duplicate keys."""
    result = {}
    for entry in node.entries:
        if entry.name in result:
            error_at(entry, f"duplicate key {entry.name!r}")
        result[entry.name] = evaluate(entry.value, constants)
    return result


def resolve_reference(node, constants):
    """Return a declared constant or report an unknown name."""
    if node.name not in constants:
        error_at(node, f"undefined constant {node.name!r}")
    return constants[node.name]


def require_number(value, node):
    """Reject dictionaries in arithmetic operations."""
    if not isinstance(value, (int, float)):
        error_at(node, "arithmetic operand must be a number")
    return value


def finite_result(value, node):
    """Reject complex and non-finite results."""
    if isinstance(value, complex):
        error_at(node, "complex arithmetic result is not supported")
    if isinstance(value, float) and not math.isfinite(value):
        error_at(node, "arithmetic result is not finite")
    return value


def evaluate_operation(node, constants):
    """Evaluate an infix plus or minus operation."""
    left = require_number(evaluate(node.left, constants), node)
    right = require_number(evaluate(node.right, constants), node)
    result = left + right if node.operator == "+" else left - right
    return finite_result(result, node)


def evaluate_call(node, constants):
    """Evaluate sqrt or pow with domain and overflow checks."""
    values = [require_number(evaluate(arg, constants), node)
              for arg in node.arguments]
    try:
        if node.name == "sqrt":
            return square_root(values[ZERO], node)
        if node.name == "pow" and len(values) == EXPECTED_POW_ARGS:
            return finite_result(values[0] ** values[1], node)
    except EvaluationError:
        raise
    except (ValueError, OverflowError, ZeroDivisionError) as error:
        error_at(node, f"invalid {node.name} operation: {error}")
    error_at(node, f"unknown function or incorrect arity: {node.name}")


def square_root(value, node):
    """Compute sqrt, preserving exact integers for perfect squares."""
    if value < ZERO:
        error_at(node, "sqrt requires a nonnegative value")
    if isinstance(value, int):
        root = math.isqrt(value)
        if root * root == value:
            return root
    return finite_result(math.sqrt(value), node)
