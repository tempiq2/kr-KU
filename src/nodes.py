"""Abstract syntax tree for the configuration language."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Number:
    """A numeric literal."""

    value: int


@dataclass(frozen=True)
class Entry:
    """A single dictionary key and value."""

    name: str
    value: Any
    line: int
    column: int


@dataclass(frozen=True)
class Dictionary:
    """A dictionary literal in source order."""

    entries: tuple


@dataclass(frozen=True)
class Reference:
    """A reference to a previously declared constant."""

    name: str
    line: int
    column: int


@dataclass(frozen=True)
class Operation:
    """A binary addition or subtraction expression."""

    operator: str
    left: Any
    right: Any
    line: int
    column: int


@dataclass(frozen=True)
class Call:
    """A supported arithmetic function call."""

    name: str
    arguments: tuple
    line: int
    column: int


@dataclass(frozen=True)
class Declaration:
    """A compile-time constant definition."""

    name: str
    value: Any
    line: int
    column: int


@dataclass(frozen=True)
class Program:
    """Constant declarations followed by an optional root value."""

    declarations: tuple
    value: Any = None
