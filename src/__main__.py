"""Command-line entry point for the YAML translator."""

import argparse
from pathlib import Path
import sys

import yaml

from .translator import TranslationError, translate


def arguments(argv=None):
    """Read the mandatory input and output file options."""
    parser = argparse.ArgumentParser(
        description="Translate the variant 18 configuration language to YAML"
    )
    parser.add_argument(
        "-i", "--input", required=True, help="source file path"
    )
    parser.add_argument(
        "-o", "--output", required=True, help="YAML output path"
    )
    return parser.parse_args(argv)


def convert_file(input_path, output_path):
    """Read a UTF-8 source and write the translated YAML as UTF-8."""
    source_path = Path(input_path)
    target_path = Path(output_path)
    if source_path.resolve() == target_path.resolve():
        raise ValueError("input and output files must be different")
    source = source_path.read_text(encoding="utf-8")
    result = translate(source)
    target_path.write_text(result, encoding="utf-8")


def main(argv=None):
    """Run the CLI and return an exit code without a traceback on errors."""
    args = arguments(argv)
    try:
        convert_file(args.input, args.output)
    except (OSError, UnicodeError, TranslationError, yaml.YAMLError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
