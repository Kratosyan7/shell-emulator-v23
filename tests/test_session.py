"""Тесты сеанса: диалог, стартовый скрипт, лог-файл."""

import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

from options import build_parser, describe
from session import Session
from shell import Shell


class TestSession(unittest.TestCase):
    """Сеанс без окна: вывод собирается в список."""

    def setUp(self) -> None:
        """Создаёт сеанс и временную папку."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.shown: list[str] = []
        self.session = Session(Shell(), self.shown.append)

    def write_file(self, name: str, text: str) -> Path:
        """Создаёт текстовый файл во временной папке."""
        path = self.folder / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_dialog(self) -> None:
        """Выводятся приглашение с вводом и ошибка."""
        prompt = self.session.shell.prompt
        self.assertFalse(self.session.run("unknown"))
        self.assertEqual(self.shown, [
            prompt + "unknown", "ошибка: unknown: команда не найдена"])

    def test_script(self) -> None:
        """Ошибка отмечена номером строки, скрипт продолжается до exit."""
        path = self.write_file(
            "start.txt", "# комментарий\n\nunknown\nexit\nunknown\n")
        self.session.run_script(path)
        prompt = self.session.shell.prompt
        self.assertEqual(self.shown, [
            prompt + "unknown", "ошибка: unknown: команда не найдена",
            "[скрипт] ошибка в строке 3 файла start.txt, строка пропущена",
            prompt + "exit"])

    def test_missing_script(self) -> None:
        """Если скрипта нет, выводится ошибка."""
        self.session.run_script(self.folder / "missing.txt")
        self.assertIn("стартовый скрипт не читается", self.shown[0])

    def test_journal(self) -> None:
        """В журнале есть время, команда и текст ошибки."""
        path = self.folder / "sub" / "log.xml"
        self.session.open_journal(path)
        for line in ("cd", "  ", "unknown <a> \x07"):
            self.session.run(line)
        events = ET.parse(path).getroot().findall("event")
        self.assertEqual([item.findtext("command") for item in events],
                         ["cd", "unknown <a> ?"])
        self.assertEqual([item.findtext("error") for item in events],
                         [None, "unknown: команда не найдена"])
        self.assertIsNotNone(
            datetime.fromisoformat(events[0].get("time")).tzinfo)

    def test_journal_is_continued(self) -> None:
        """Следующий сеанс дописывает события в тот же журнал."""
        path = self.folder / "log.xml"
        for _ in range(2):
            self.session.open_journal(path)
            self.session.run("cd")
        self.assertEqual(len(ET.parse(path).getroot()), 2)

    def test_foreign_file_is_kept(self) -> None:
        """Файл, который не является журналом, не перезаписывается."""
        for text in ("обычный текст", "<page/>"):
            with self.subTest(text=text):
                path = self.write_file("other.xml", text)
                self.session.open_journal(path)
                self.assertIsNone(self.session.journal)
                self.assertIn("ошибка: ", self.shown[-1])
                self.assertEqual(path.read_text(encoding="utf-8"), text)


class TestOptions(unittest.TestCase):
    """Параметры командной строки."""

    def test_describe(self) -> None:
        """Выводятся все параметры, в том числе не заданные."""
        options = build_parser().parse_args(["--log", "a.xml"])
        self.assertEqual(describe(options).splitlines(), [
            "[параметр] vfs = не задан",
            "[параметр] log = a.xml",
            "[параметр] script = не задан"])


if __name__ == "__main__":
    unittest.main()
