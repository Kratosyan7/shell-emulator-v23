"""Разбор введённой строки на имя команды и аргументы."""

import re
from collections.abc import Mapping

VARIABLE = re.compile(r"\$(?:\{(\w+)\}|(\w+))")
TOKEN = re.compile(r"""
    (?P<space>\s+)
    | '(?P<single>[^']*)'
    | "(?P<double>[^"]*)"
    | (?P<plain>[^\s'"]+)
""", re.VERBOSE)


class ParseError(Exception):
    """Строку нельзя разобрать: не закрыта кавычка."""


def expand(text: str, env: Mapping[str, str]) -> str:
    """Подставляет значения $NAME и ${NAME}; неизвестные — пустые."""
    return VARIABLE.sub(
        lambda found: env.get(found[1] or found[2], ""), text)


def split_line(line: str, env: Mapping[str, str]) -> list[str]:
    """Делит строку на слова с учётом кавычек и переменных окружения.

    В одинарных кавычках текст остаётся как есть, в двойных и без
    кавычек раскрываются переменные. Значение переменной с пробелами
    не делится на несколько слов.
    """
    words: list[str] = []
    current: str | None = None
    position = 0
    while position < len(line):
        found = TOKEN.match(line, position)
        if found is None:
            raise ParseError("не закрыта кавычка")
        position = found.end()
        kind = found.lastgroup
        if kind == "space":
            if current is not None:
                words.append(current)
            current = None
            continue
        text = found[kind]
        if kind != "single":
            text = expand(text, env)
        if text or kind != "plain":
            current = (current or "") + text
    if current is not None:
        words.append(current)
    return words
