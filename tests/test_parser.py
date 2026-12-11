"""Проверки грамматики варианта 10."""

import unittest

from src.parser import ConfigSyntaxError, parse_config


class ParserTests(unittest.TestCase):
    """Разбор примитивов, составных значений и объявлений."""

    def test_numeric_literals(self):
        """Разобрать обе допустимые формы дроби."""
        for source in ("0.0", ".5", "23.007"):
            with self.subTest(source=source):
                root = parse_config(source)
                self.assertEqual(root.children[0].data, "number")

    def test_multiline_string(self):
        """Сохранить пробелы, переносы и знаки внутри строки."""
        root = parse_config("[[пробелы\n  =, { и |]]")
        token = root.children[0].children[0]
        self.assertEqual(token, "[[пробелы\n  =, { и |]]")

    def test_nested_constructs(self):
        """Разобрать вложенные словари, массивы и ссылки."""
        root = parse_config("var X := (); {ITEMS = ({X = |X|}, {})}")
        self.assertEqual(
            [child.data for child in root.children],
            ["declaration", "dictionary"],
        )

    def test_invalid_syntax(self):
        """Отклонить ошибки разделителей, имён и чисел."""
        examples = (
            "12", "1.", "-1.0", "{bad = .5}", "{A1 = .5}",
            "{A : .5}", "{A =}", "{A = .5, B = .1}",
            "(.5 .3)", "(.5,)", "[[unfinished", "|NAME",
            "var A := .5 {X = |A|}", "{X = .5} {Y = .6}",
            "varA := .5; |A|",
        )
        for source in examples:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigSyntaxError, "строка"):
                    parse_config(source)
