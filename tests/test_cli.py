"""Сквозные проверки интерфейса и XML."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as xml


PROJECT = Path(__file__).resolve().parents[1]


def run_cli(*args):
    """Запустить инструмент так же, как из командной строки."""
    return subprocess.run(
        [sys.executable, "-m", "src.main", *args],
        cwd=PROJECT,
        capture_output=True,
        check=False,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )


class CliTests(unittest.TestCase):
    """Результаты трёх примеров и обработка ошибок."""

    def test_examples(self):
        """Запустить три практических примера и разобрать их XML."""
        expected = {
            "weather": ("STATION", "Северная"),
            "library": ("BRANCH", "Центральная библиотека"),
            "game": ("LEVEL", "Лес"),
        }
        for example, (name, value) in expected.items():
            with self.subTest(example=example):
                result = run_cli("--input", f"examples/{example}.cfg")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, b"")
                root = xml.fromstring(result.stdout)
                self.assertEqual(root.tag, "config")
                key = f"./dictionary/entry[@name='{name}']/string"
                self.assertEqual(root.findtext(key), value)

    def test_xml_types_order_and_escaping(self):
        """Проверить тип, порядок, вложенные элементы и XML-экранирование."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.cfg"
            source = "{ DATA = (.50, [[< & >]], {EMPTY = ()}) }"
            path.write_text(source, encoding="utf-8")
            result = run_cli("--input", str(path))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b"&lt; &amp; &gt;", result.stdout)
        root = xml.fromstring(result.stdout)
        array = root.find("./dictionary/entry/array")
        self.assertEqual([item[0].tag for item in array], [
            "number", "string", "dictionary",
        ])
        self.assertEqual(array[0].findtext("number"), ".50")
        self.assertEqual(array[1].findtext("string"), "< & >")
        empty = array[2].find("./dictionary/entry/array")
        self.assertIsNotNone(empty)

    def test_errors_leave_stdout_empty(self):
        """Ошибки синтаксиса и чтения направляются в stderr."""
        for name in ("examples/invalid.cfg", "missing-input.cfg"):
            with self.subTest(name=name):
                result = run_cli("--input", name)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, b"")
                self.assertIn("Ошибка", result.stderr.decode("utf-8"))

    def test_cli_requires_input(self):
        """Без обязательного ключа argparse возвращает код 2."""
        result = run_cli()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")

    def test_invalid_xml_character(self):
        """Не выводить XML с недопустимым управляющим символом."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "control.cfg"
            path.write_bytes(b"[[\x01]]")
            result = run_cli("--input", str(path))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, b"")
        self.assertIn("недопустимый символ XML", result.stderr.decode("utf-8"))
