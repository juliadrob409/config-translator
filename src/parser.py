"""Syntax analysis for the educational configuration language."""

from lark import Lark, UnexpectedInput

GRAMMAR = r"""
    start: definition* struct

    definition: "def" NAME "=" value
    ?value: NUMBER          -> number
          | struct
          | "[" NAME "]"    -> reference

    struct: "struct" "{" [pair ("," pair)* [","]] "}"
    pair: NAME "=" value

    NAME: /[_a-z]+/
    NUMBER: /[1-9][0-9]*/

    LINE_COMMENT: /%[^\n]*/
    BLOCK_COMMENT: /#\|[\s\S]*?\|#/

    %import common.WS
    %ignore WS
    %ignore LINE_COMMENT
    %ignore BLOCK_COMMENT
"""

_parser = Lark(GRAMMAR, start="start", parser="lalr")


def parse(source: str):
    """Parse source text and return its syntax tree.

    Raises ValueError with a readable location when the source is invalid.
    """
    try:
        return _parser.parse(source)
    except UnexpectedInput as error:
        message = (
            f"Ошибка: строка {error.line}, "
            f"столбец {error.column}\n"
            f"{error.get_context(source)}"
        )
        raise ValueError(message) from error
