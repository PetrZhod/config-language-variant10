"""Вычисление констант и превращение дерева в значения."""

from dataclasses import dataclass

from lark import Tree


class ConfigValueError(ValueError):
    """Конфигурация синтаксически верна, но содержит неверное значение."""


@dataclass(frozen=True)
class Number:
    """Исходная запись дроби, включая точку и ведущие нули."""

    text: str


def _reference(name, constants):
    """Вернуть значение уже объявленной константы."""
    if name not in constants:
        raise ConfigValueError(f"неизвестная константа {name}")
    return constants[name]


def _dictionary(entries, constants):
    """Вычислить значения словаря и обнаружить дубликаты ключей."""
    result = {}
    for entry in entries:
        name, value = entry.children
        if name in result:
            raise ConfigValueError(f"повторный ключ {name}")
        result[str(name)] = _value(value, constants)
    return result


def _value(node: Tree, constants: dict):
    """Вычислить одно значение, в том числе внутри контейнера."""
    match node.data:
        case "number":
            return Number(str(node.children[0]))
        case "string":
            return str(node.children[0]).removeprefix("[[").removesuffix("]]")
        case "array":
            return [_value(child, constants) for child in node.children]
        case "dictionary":
            return _dictionary(node.children, constants)
        case "reference":
            return _reference(node.children[0], constants)
    raise ConfigValueError(f"неизвестное правило {node.data}")


def evaluate(tree: Tree):
    """Вычислить объявления по порядку и вернуть итоговое значение."""
    constants = {}
    *declarations, root = tree.children
    for declaration in declarations:
        name, value = declaration.children
        if name in constants:
            raise ConfigValueError(f"повторное объявление {name}")
        constants[str(name)] = _value(value, constants)
    return _value(root, constants)
