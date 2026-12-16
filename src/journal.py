"""Журнал вызова команд в формате XML."""

import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

ROOT_TAG = "log"


class JournalError(Exception):
    """Журнал нельзя прочитать или записать."""


class Journal:
    """Файл журнала; новые события добавляются к уже записанным."""

    def __init__(self, path: Path) -> None:
        """Открывает существующий журнал или создаёт новый."""
        self.path = path
        self.root = ET.Element(ROOT_TAG)
        if path.exists():
            self.root = self.load()
        self.save()

    def load(self) -> ET.Element:
        """Читает журнал; чужой файл не перезаписывается."""
        try:
            root = ET.parse(self.path).getroot()
        except (OSError, ET.ParseError) as error:
            raise JournalError(
                f"лог-файл {self.path} не читается: {error}") from error
        if root.tag != ROOT_TAG:
            raise JournalError(f"{self.path} — не лог-файл эмулятора")
        return root

    def save(self) -> None:
        """Записывает журнал на диск."""
        ET.indent(self.root)
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            ET.ElementTree(self.root).write(
                self.path, encoding="utf-8", xml_declaration=True)
        except OSError as error:
            raise JournalError(
                f"не удалось записать лог-файл: {error}") from error

    def record(self, line: str, error: str = "") -> None:
        """Добавляет событие: время, строку команды и текст ошибки."""
        stamp = datetime.now().astimezone().isoformat(timespec="seconds")
        event = ET.SubElement(self.root, "event", time=stamp)
        ET.SubElement(event, "command").text = clean(line)
        if error:
            ET.SubElement(event, "error").text = clean(error)
        self.save()


def clean(text: str) -> str:
    """Заменяет управляющие символы, которые запрещены в XML."""
    return "".join(char if char.isprintable() else "?" for char in text)
