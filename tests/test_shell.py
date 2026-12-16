"""Тесты выполнения команд."""

import unittest

from shell import Shell, ShellError


class TestShell(unittest.TestCase):
    """Поиск и выполнение команд."""

    def setUp(self) -> None:
        """Создаёт новую оболочку."""
        self.shell = Shell()

    def test_stubs(self) -> None:
        """Заглушки выводят имя и аргументы."""
        self.assertEqual(self.shell.execute("ls 'a b' c"),
                         "ls ['a b', 'c']")
        self.assertEqual(self.shell.execute("cd /"), "cd ['/']")

    def test_empty_line(self) -> None:
        """Пустая строка ничего не делает."""
        self.assertEqual(self.shell.execute("  "), "")

    def test_errors(self) -> None:
        """Неизвестная команда и незакрытая кавычка — ошибки."""
        for line in ("unknown", "ls 'a", "exit now"):
            with self.subTest(line=line), self.assertRaises(ShellError):
                self.shell.execute(line)
        self.assertTrue(self.shell.running)

    def test_exit(self) -> None:
        """Команда exit завершает сеанс."""
        self.shell.execute("exit")
        self.assertFalse(self.shell.running)


if __name__ == "__main__":
    unittest.main()
