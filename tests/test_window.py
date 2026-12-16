"""Тесты окна; без Tkinter или дисплея пропускаются."""

import unittest

from shell import Shell

try:
    import tkinter as tk

    from window import Window
except ImportError as error:
    REASON = str(error)
else:
    try:
        tk.Tk().destroy()
        REASON = ""
    except tk.TclError as error:
        REASON = str(error)


@unittest.skipIf(REASON, f"окно недоступно: {REASON}")
class TestWindow(unittest.TestCase):
    """Ввод команд через окно."""

    def setUp(self) -> None:
        """Открывает окно."""
        self.root = tk.Tk()
        self.window = Window(self.root, Shell())

    def type(self, line: str) -> None:
        """Вводит строку в поле и нажимает Enter."""
        self.window.entry.insert(0, line)
        self.window.submit()

    def test_title_and_dialog(self) -> None:
        """Заголовок содержит пользователя и узел, ввод выполняется."""
        self.addCleanup(self.root.destroy)
        identity = self.window.session.shell.identity
        self.assertEqual(self.root.title(), f"Эмулятор - [{identity}]")
        self.type("unknown")
        text = self.window.output.get("1.0", "end")
        self.assertIn("unknown: команда не найдена", text)
        self.assertEqual(self.window.entry.get(), "")

    def test_exit_closes_window(self) -> None:
        """После exit окно закрыто."""
        self.type("exit")
        with self.assertRaises(tk.TclError):
            self.root.title()


if __name__ == "__main__":
    unittest.main()
