"""Тесты выполнения команд."""

import unittest

from shell import Shell, ShellError
from vfs import Vfs


class TestShell(unittest.TestCase):
    """Поиск и выполнение команд."""

    def setUp(self) -> None:
        """Создаёт новую оболочку."""
        self.shell = Shell()

    def test_prompt(self) -> None:
        """Приглашение содержит текущий каталог."""
        self.shell.vfs = Vfs({"a": {"b": {}}})
        self.shell.execute("cd a/b")
        self.assertEqual(self.shell.prompt, f"{self.shell.identity}:/a/b$ ")

    def test_empty_line(self) -> None:
        """Пустая строка ничего не делает."""
        self.assertEqual(self.shell.execute("  "), "")

    def test_errors(self) -> None:
        """Неизвестная команда и незакрытая кавычка — ошибки."""
        for line in ("unknown", "ls 'a", "exit now", "ls none"):
            with self.subTest(line=line), self.assertRaises(ShellError):
                self.shell.execute(line)
        self.assertTrue(self.shell.running)

    def test_exit(self) -> None:
        """Команда exit завершает сеанс."""
        self.shell.execute("exit")
        self.assertFalse(self.shell.running)


if __name__ == "__main__":
    unittest.main()
