"""Параметры командной строки эмулятора."""

import argparse
from pathlib import Path

NOT_SET = "не задан"


def build_parser() -> argparse.ArgumentParser:
    """Описывает параметры запуска."""
    parser = argparse.ArgumentParser(description="Эмулятор оболочки ОС.")
    parser.add_argument("--vfs", type=Path, metavar="ПУТЬ",
                        help="ZIP-архив с виртуальной файловой системой")
    parser.add_argument("--log", type=Path, metavar="ПУТЬ",
                        help="лог-файл в формате XML")
    parser.add_argument("--script", type=Path, metavar="ПУТЬ",
                        help="стартовый скрипт с командами эмулятора")
    return parser


def describe(options: argparse.Namespace) -> str:
    """Отладочный вывод всех параметров, по одному в строке."""
    return "\n".join(
        f"[параметр] {name} = {NOT_SET if value is None else value}"
        for name, value in vars(options).items())
