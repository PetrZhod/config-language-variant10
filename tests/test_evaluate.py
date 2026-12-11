"""Проверки констант и вложенных значений."""

import unittest

from src.evaluate import ConfigValueError, Number, evaluate
from src.parser import parse_config


class EvaluationTests(unittest.TestCase):
    """Вычисление дерева в значения без потери типа."""

    def test_constants_of_all_types(self):
        """Разрешить повторное использование примитивов и контейнеров."""
        source = """
var NUM := .050;
var TEXT := [[.050]];
var ARRAY := (|NUM|, |TEXT|, ());
var ITEM := {DATA = |ARRAY| EMPTY = {}};
{FIRST = |ITEM| SECOND = |ITEM| RAW = |NUM|}
"""
        result = evaluate(parse_config(source))
        expected = {"DATA": [Number(".050"), ".050", []], "EMPTY": {}}
        self.assertEqual(
            result,
            {"FIRST": expected, "SECOND": expected, "RAW": Number(".050")},
        )

    def test_literal_root(self):
        """Разрешить строку как корень документа."""
        self.assertEqual(evaluate(parse_config("[[]]")), "")

    def test_unknown_reference(self):
        """Сообщить имя несуществующей константы, даже внутри массива."""
        with self.assertRaisesRegex(ConfigValueError, "неизвестная .* MISSING"):
            evaluate(parse_config("{DATA = (.3, |MISSING|)}"))

    def test_forward_reference(self):
        """Отклонить ссылку на более позднее объявление."""
        source = "var A := |B|; var B := .3; |A|"
        with self.assertRaisesRegex(ConfigValueError, "неизвестная .* B"):
            evaluate(parse_config(source))

    def test_duplicates(self):
        """Сообщить о повторном ключе или объявлении."""
        examples = ("var A := .2; var A := .3; |A|", "{A = .2 A = .3}")
        for source in examples:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigValueError, "повтор"):
                    evaluate(parse_config(source))
