"""Грамматика Lark и сообщения о синтаксических ошибках."""

from pathlib import Path

from lark import Lark, Tree, UnexpectedInput


class ConfigSyntaxError(ValueError):
    """Текст не соответствует грамматике конфигурации."""


GRAMMAR = Path(__file__).with_name("config.lark")
PARSER = Lark.open(
    str(GRAMMAR),
    parser="lalr",
    maybe_placeholders=False,
)


def parse_config(source: str) -> Tree:
    """Разобрать документ и вернуть дерево Lark."""
    try:
        return PARSER.parse(source)
    except UnexpectedInput as error:
        context = error.get_context(source).rstrip()
        location = f"строка {error.line}, столбец {error.column}"
        raise ConfigSyntaxError(
            f"синтаксическая ошибка ({location})\n{context}"
        ) from error
