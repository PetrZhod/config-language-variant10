"""Преобразование значений в XML с явными типами."""

import re
from xml.etree import ElementTree as xml

from src.evaluate import ConfigValueError, Number


INVALID_XML = re.compile(
    r"[^\x09\x0A\x0D\x20-\uD7FF\uE000-\uFFFD\U00010000-\U0010FFFF]"
)


def _xml_text(text: str) -> str:
    """Проверить, что строку можно записать в XML 1.0."""
    if INVALID_XML.search(text):
        raise ConfigValueError("строка содержит недопустимый символ XML")
    return text


def _write(parent: xml.Element, value) -> None:
    """Добавить значение со своим типом и сохранить порядок элементов."""
    if isinstance(value, Number):
        xml.SubElement(parent, "number").text = value.text
    elif isinstance(value, str):
        xml.SubElement(parent, "string").text = _xml_text(value)
    elif isinstance(value, list):
        array = xml.SubElement(parent, "array")
        for item in value:
            _write(xml.SubElement(array, "item"), item)
    elif isinstance(value, dict):
        dictionary = xml.SubElement(parent, "dictionary")
        for name, item in value.items():
            _write(xml.SubElement(dictionary, "entry", name=name), item)
    else:
        raise ConfigValueError("неподдерживаемый тип значения")


def render_xml(value) -> bytes:
    """Вернуть оформленный XML в кодировке UTF-8."""
    root = xml.Element("config")
    _write(root, value)
    xml.indent(root, space="  ")
    document = xml.tostring(root, encoding="utf-8", xml_declaration=True)
    return document.replace(b"\r", b"&#13;") + b"\n"
