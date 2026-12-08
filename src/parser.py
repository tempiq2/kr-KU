"""Build and run the pyparsing grammar for variant 18."""

import pyparsing as pp

from .nodes import Call, Declaration, Dictionary, Entry, Number
from .nodes import Operation, Program, Reference


def position(source, location):
    """Return a 1-based source location."""
    return pp.lineno(location, source), pp.col(location, source)


def entry_action(source, location, tokens):
    """Build a dictionary entry."""
    line, column = position(source, location)
    return Entry(tokens[0], tokens[1], line, column)


def reference_action(source, location, tokens):
    """Build a constant reference."""
    line, column = position(source, location)
    return Reference(tokens[0], line, column)


def declaration_action(source, location, tokens):
    """Build a constant declaration."""
    line, column = position(source, location)
    return Declaration(tokens[0], tokens[1], line, column)


def operation_action(source, location, tokens):
    """Create a left-associative sequence of additions and subtractions."""
    line, column = position(source, location)
    node = tokens[0]
    for index in range(1, len(tokens), 2):
        node = Operation(tokens[index], node, tokens[index + 1], line, column)
    return node


def call_action(name):
    """Create a parse action for one named arithmetic function."""
    def action(source, location, tokens):
        """Build the function-call node."""
        line, column = position(source, location)
        return Call(name, tuple(tokens), line, column)
    return action


def expression_grammar(name, binary):
    """Construct infix expressions with grouped and nested calls."""
    expression = pp.Forward()
    wrapped = pp.Suppress("#(") + expression + pp.Suppress(")")
    grouped = pp.Suppress("(") + expression + pp.Suppress(")")
    square = pp.Suppress(pp.Keyword("sqrt")) + grouped.copy()
    square.set_parse_action(call_action("sqrt"))
    power = (pp.Suppress(pp.Keyword("pow")) + pp.Suppress("(") + expression
             + pp.Suppress(",") + expression + pp.Suppress(")"))
    power.set_parse_action(call_action("pow"))
    decimal = pp.Regex(r"(?:0|[1-9][0-9]*)(?![a-zA-Z0-9_])")
    decimal.set_parse_action(lambda t: Number(int(t[0])))
    reference = name.copy().set_parse_action(reference_action)
    atom = square | power | wrapped | grouped | binary | decimal | reference
    expression <<= atom + pp.ZeroOrMore(pp.one_of("+ -") + atom)
    expression.set_parse_action(operation_action)
    return wrapped


def make_parser():
    """Construct the complete document grammar using pyparsing."""
    name = pp.Regex(r"[a-zA-Z]+(?![a-zA-Z0-9_])")
    binary = pp.Regex(r"0[bB][01]+(?![a-zA-Z0-9_])")
    binary.set_parse_action(lambda t: Number(int(t[0], 2)))
    expression = expression_grammar(name, binary)
    value = pp.Forward()
    entry = name + pp.Suppress("=") + value
    entry.set_parse_action(entry_action)
    dictionary = pp.Suppress("{") + pp.ZeroOrMore(entry) + pp.Suppress("}")
    dictionary.set_parse_action(lambda t: Dictionary(tuple(t)))
    value <<= dictionary | expression | binary
    declaration = pp.Suppress(pp.Keyword("var")) + name + pp.Suppress(":=")
    declaration += value + pp.Suppress(";")
    declaration.set_parse_action(declaration_action)
    return pp.ZeroOrMore(declaration) + pp.Optional(value) + pp.StringEnd()


def parse(source):
    """Parse a complete program and return its abstract syntax tree."""
    tokens = list(make_parser().parse_string(source, parse_all=True))
    if not tokens:
        raise pp.ParseException(source, 0, "expected a value or declaration")
    if isinstance(tokens[-1], Declaration):
        return Program(tuple(tokens), None)
    return Program(tuple(tokens[:-1]), tokens[-1])
