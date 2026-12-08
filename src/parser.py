"""Build the grammar using the pyparsing parser combinator library."""

import pyparsing as pp

from .nodes import Dictionary, Entry, Number


def position(source, location):
    """Return a 1-based source location."""
    return pp.lineno(location, source), pp.col(location, source)


def entry_action(source, location, tokens):
    """Build a dictionary entry node."""
    line, column = position(source, location)
    return Entry(tokens[0], tokens[1], line, column)


def make_parser():
    """Construct a parser for numbers and nested dictionaries."""
    name = pp.Regex(r"[a-zA-Z]+(?![a-zA-Z0-9_])")
    binary = pp.Regex(r"0[bB][01]+(?![a-zA-Z0-9_])")
    binary.set_parse_action(lambda t: Number(int(t[0], 2)))
    value = pp.Forward()
    entry = name + pp.Suppress("=") + value
    entry.set_parse_action(entry_action)
    dictionary = pp.Suppress("{") + pp.ZeroOrMore(entry) + pp.Suppress("}")
    dictionary.set_parse_action(lambda t: Dictionary(tuple(t)))
    value <<= dictionary | binary
    return value + pp.StringEnd()


def parse(source):
    """Parse one complete input document."""
    return make_parser().parse_string(source, parse_all=True)[0]
