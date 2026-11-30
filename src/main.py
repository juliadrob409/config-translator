"""Command-line entry point."""

import sys

import yaml

from src.converter import convert


def main() -> int:
    """Read source from stdin and write YAML to stdout."""
    source = sys.stdin.read()
    try:
        sys.stdout.write(convert(source))
    except (ValueError, yaml.YAMLError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
