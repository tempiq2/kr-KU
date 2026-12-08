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
