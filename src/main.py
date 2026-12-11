"""Командная строка транслятора конфигураций."""

import argparse
from pathlib import Path
import sys

from src.evaluate import evaluate
from src.parser import parse_config
from src.xml_output import render_xml


def create_parser() -> argparse.ArgumentParser:
    """Описать обязательный путь к входному файлу."""
    parser = argparse.ArgumentParser(
        description="Преобразовать конфигурацию варианта 10 в XML.",
    )
    parser.add_argument(
        "--input",
        type=Path,
        required=True,
        metavar="ФАЙЛ",
        help="путь к текстовому файлу UTF-8",
    )
    return parser


def translate(path: Path) -> bytes:
    """Прочитать файл, разобрать, вычислить и вывести XML как байты."""
    with path.open(encoding="utf-8", newline="") as stream:
        source = stream.read()
    return render_xml(evaluate(parse_config(source)))


def main() -> int:
    """Запустить транслятор и направить ошибки в stderr."""
    args = create_parser().parse_args()
    try:
        document = translate(args.input)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    except RecursionError:
        print("Ошибка: слишком много уровней вложенности", file=sys.stderr)
        return 1
    sys.stdout.buffer.write(document)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
