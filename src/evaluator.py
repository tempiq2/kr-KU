"""Convert syntax nodes to Python values."""

from .nodes import Dictionary, Number


class EvaluationError(ValueError):
    """Report a semantic problem in the source document."""


def evaluate(node):
    """Evaluate a number or dictionary literal."""
    if isinstance(node, Number):
        return node.value
    if isinstance(node, Dictionary):
        return evaluate_dictionary(node)
    raise EvaluationError("unknown syntax node")


def evaluate_dictionary(node):
    """Evaluate a dictionary, rejecting duplicate keys."""
    result = {}
    for entry in node.entries:
        if entry.name in result:
            raise EvaluationError(
                f"line {entry.line}, column {entry.column}: "
                f"duplicate key {entry.name!r}"
            )
        result[entry.name] = evaluate(entry.value)
    return result
