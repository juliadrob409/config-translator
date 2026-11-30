
"""Evaluate parsed syntax trees and resolve constants."""

from lark import Tree, Token


def evaluate_value(node, constants):
    """Convert a syntax tree node into a Python value."""
    if isinstance(node, Token):
        if node.type == "NUMBER":
            return int(node)
        raise ValueError(f"Неожиданный токен: {node}")

    if node.data == "number":
        return int(node.children[0])

    if node.data == "reference":
        return resolve_reference(node, constants)

    if node.data == "struct":
        return evaluate_struct(node, constants)

    raise ValueError(f"Неизвестный узел: {node.data}")


def resolve_reference(node, constants):
    """Find and return a previously declared constant."""
    name = str(node.children[0])

    if name not in constants:
        raise ValueError(f"Неизвестная константа: {name}")

    return constants[name]


def evaluate_struct(node, constants):
    """Convert a struct node into a Python dictionary."""
    result = {}

    for pair in node.children:
        name = str(pair.children[0])

        if name in result:
            raise ValueError(f"Повтор ключа словаря: {name}")

        result[name] = evaluate_value(pair.children[1], constants)

    return result


def process_definition(node, constants):
    """Register a constant declaration."""
    name = str(node.children[0])

    if name in constants:
        raise ValueError(f"Константа объявлена: {name}")

    constants[name] = evaluate_value(node.children[1], constants)


def process_config(node, config, constants):
    """Process the root configuration dictionary."""
    if config is not None:
        raise ValueError("Повторный корневой словарь")

    return evaluate_struct(node, constants)


def evaluate(tree: Tree):
    """Convert a syntax tree into Python values and resolve constants."""
    constants = {}
    config = None

    for child in tree.children:
        if child.data == "definition":
            process_definition(child, constants)

        elif child.data == "struct":
            config = process_config(child, config, constants)

        else:
            raise ValueError(
                f"Неожиданный узел: {child.data}"
            )

    if config is None:
        raise ValueError("Нет корневого словаря struct")

    return config
