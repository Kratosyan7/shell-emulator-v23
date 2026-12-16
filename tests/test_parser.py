"""Тесты разбора строки."""

import unittest

from parser import ParseError, split_line

ENV = {"HOME": "/home/user", "NAME": "два слова"}


class TestSplitLine(unittest.TestCase):
    """Деление строки на слова."""

    def check(self, line: str, *expected: str) -> None:
        """Сравнивает результат разбора с ожидаемыми словами."""
        with self.subTest(line=line):
            self.assertEqual(split_line(line, ENV), list(expected))

    def test_spaces(self) -> None:
        """Лишние пробелы не создают пустых слов."""
        self.check("")
        self.check("   ")
        self.check("  ls   a  b ", "ls", "a", "b")

    def test_quotes(self) -> None:
        """Кавычки объединяют слова, части склеиваются."""
        self.check("cat 'a b' \"c d\"", "cat", "a b", "c d")
        self.check("cat a' 'b\"c\"", "cat", "a bc")
        self.check("cat '' \"\"", "cat", "", "")
        self.check("cat \"it's\"", "cat", "it's")

    def test_variables(self) -> None:
        """Переменные раскрываются вне одинарных кавычек."""
        self.check("cd $HOME", "cd", "/home/user")
        self.check("cd ${HOME}/docs", "cd", "/home/user/docs")
        self.check('cat "$NAME"', "cat", "два слова")
        self.check("cat $NAME", "cat", "два слова")
        self.check("cat '$HOME'", "cat", "$HOME")

    def test_unknown_variable(self) -> None:
        """Неизвестная переменная без кавычек не даёт слова."""
        self.check("ls $NONE", "ls")
        self.check('ls "$NONE"', "ls", "")
        self.check("ls a$NONE", "ls", "a")
        self.check("ls $ 5$", "ls", "$", "5$")

    def test_unclosed_quote(self) -> None:
        """Незакрытая кавычка — ошибка."""
        for line in ("cat 'a", 'cat "a', "cat a'"):
            with self.subTest(line=line), self.assertRaises(ParseError):
                split_line(line, ENV)


if __name__ == "__main__":
    unittest.main()
