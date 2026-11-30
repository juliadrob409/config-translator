"""Tests for all language constructions and common errors."""

import pytest

from src.converter import convert
from src.parser import parse
from src.transformer import evaluate


def test_number():
    assert evaluate(parse("struct { value = 42 }")) == {"value": 42}


def test_line_comment():
    assert evaluate(parse("% comment\nstruct { value = 7 }")) == {
        "value": 7
    }


def test_block_comment():
    source = "#| first\nsecond |# struct { value = 8 }"
    assert evaluate(parse(source)) == {"value": 8}


def test_constant_and_reference():
    source = "def amount = 15\nstruct { price = [amount] }"
    assert evaluate(parse(source)) == {"price": 15}


def test_nested_structures():
    source = """
    struct {
        server = struct {
            port = 8080,
            backup = struct { port = 8081 }
        }
    }
    """
    result = evaluate(parse(source))
    assert result["server"]["backup"]["port"] == 8081


def test_multiple_constants():
    source = """
    def base = 10
    def total = [base]
    struct { first = [base], second = [total] }
    """
    assert evaluate(parse(source)) == {"first": 10, "second": 10}


def test_trailing_comma():
    assert evaluate(parse("struct { value = 1, }")) == {"value": 1}


def test_unknown_constant():
    with pytest.raises(
        ValueError, match="Неизвестная константа"
    ):
        evaluate(parse("struct { value = [missing] }"))


def test_duplicate_constant():
    source = "def x = 1\ndef x = 2\nstruct { value = 3 }"
    with pytest.raises(ValueError, match="Константа"):
        evaluate(parse(source))


def test_duplicate_key():
    with pytest.raises(ValueError, match="Повтор ключа"):
        evaluate(parse("struct { value = 1, value = 2 }"))


@pytest.mark.parametrize("source", [
    "struct { value = 0 }",
    "struct { Value = 1 }",
    "struct { value = }",
    "struct { value = 1",
    "struct { value = 1,, other = 2 }",
    "def x = 1",
    "struct { value = [unknown] }",
])
def test_invalid_or_incomplete_input(source):
    if "[unknown]" in source:
        with pytest.raises(ValueError):
            evaluate(parse(source))
    else:
        with pytest.raises(ValueError):
            parse(source)


def test_yaml_output():
    result = convert("def port = 8080\nstruct { server = [port] }")
    assert "server: 8080" in result
