"""Convert source text to YAML."""

import yaml

from src.parser import parse
from src.transformer import evaluate


def convert(source: str) -> str:
    """Parse, evaluate and serialize configuration as YAML."""
    syntax_tree = parse(source)
    data = evaluate(syntax_tree)
    return yaml.safe_dump(
        data,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    )
