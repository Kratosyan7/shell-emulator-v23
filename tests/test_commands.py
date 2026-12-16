"""Тесты команд эмулятора."""

import copy
import tempfile
import unittest
import zipfile
from pathlib import Path

from shell import Shell, ShellError
from vfs import Vfs, load_zip

TREE = {
    "docs": {"old": {"a.txt": b"A\n"}, "b.txt": b"B"},
    "colors.txt": b"red\nred\nblue\nred\n",
    "icon.bin": b"\x00\xff",
    ".hidden": b"",
    "two words": b"\xd0\x94\xd0\xb0\n",
}


class CommandTest(unittest.TestCase):
    """Общая подготовка: оболочка с небольшой VFS."""

    def setUp(self) -> None:
        """Создаёт оболочку."""
        self.shell = Shell()
        self.shell.vfs = Vfs(copy.deepcopy(TREE))

    def check(self, line: str, expected: str) -> None:
        """Сравнивает вывод команды с ожидаемым."""
        with self.subTest(line=line):
            self.assertEqual(self.shell.execute(line), expected)

    def check_errors(self, *lines: str) -> None:
        """Проверяет, что каждая строка заканчивается ошибкой."""
        for line in lines:
            with self.subTest(line=line), self.assertRaises(ShellError):
                self.shell.execute(line)


class TestLs(CommandTest):
    """Команда ls."""

    def test_directory(self) -> None:
        """Имена выводятся по алфавиту, скрытые — с ключом -a."""
        self.check("ls", "colors.txt\ndocs\nicon.bin\ntwo words")
        self.check("ls -a", ".hidden\ncolors.txt\ndocs\nicon.bin\ntwo words")
        self.check("ls docs/old/..", "b.txt\nold")

    def test_long(self) -> None:
        """Ключ -l добавляет тип и размер."""
        self.check("ls -l docs", "-        1 b.txt\nd        - old")

    def test_several_paths(self) -> None:
        """Сначала файлы, затем каталоги с заголовками."""
        self.check("ls docs colors.txt docs/old",
                   "colors.txt\n\ndocs:\nb.txt\nold\n\ndocs/old:\na.txt")

    def test_errors(self) -> None:
        """Нет пути, файл вместо каталога, неизвестный ключ."""
        self.check_errors("ls none", "ls none/..", "ls colors.txt/",
                          "ls colors.txt/..", "ls -z", "ls ''")


class TestCd(CommandTest):
    """Команда cd."""

    def test_moves(self) -> None:
        """Поддерживаются абсолютные и относительные пути."""
        steps = (("docs/old", "/docs/old"), ("..", "/docs"), (".", "/docs"),
                 ("/docs/./old/", "/docs/old"), ("../../..", "/"),
                 ("docs", "/docs"), ("", "/"))
        for path, location in steps:
            self.check(f"cd {path}", "")
            self.assertEqual(self.shell.vfs.location, location)

    def test_errors(self) -> None:
        """После ошибки текущий каталог не меняется."""
        self.shell.execute("cd docs")
        self.check_errors("cd none", "cd b.txt", "cd old old", "cd -x")
        self.assertEqual(self.shell.vfs.location, "/docs")


class TestCat(CommandTest):
    """Команда cat."""

    def test_files(self) -> None:
        """Файлы выводятся подряд, имя может быть в кавычках."""
        self.check("cat docs/old/a.txt docs/b.txt", "A\nB")
        self.check("cat 'two words'", "Да")
        self.check("cat .hidden", "")

    def test_numbers(self) -> None:
        """Ключ -n нумерует строки."""
        self.check("cat -n docs/old/a.txt docs/b.txt",
                   "     1  A\n     2  B")

    def test_binary(self) -> None:
        """Двоичный файл выводится в base64."""
        self.check("cat icon.bin", "AP8=")

    def test_errors(self) -> None:
        """Нет файла, каталог, нет аргументов."""
        self.check_errors("cat", "cat none", "cat docs", "cat -x a")


class TestUniq(CommandTest):
    """Команда uniq."""

    def test_modes(self) -> None:
        """Объединяются только соседние строки."""
        self.check("uniq colors.txt", "red\nblue\nred")
        self.check("uniq -c colors.txt",
                   "     2 red\n     1 blue\n     1 red")
        self.check("uniq -d colors.txt", "red")
        self.check("uniq -u colors.txt", "blue\nred")
        self.check("uniq -cd -- colors.txt", "     2 red")
        self.check("uniq .hidden", "")

    def test_errors(self) -> None:
        """Нужен ровно один текстовый файл."""
        self.check_errors("uniq", "uniq docs", "uniq icon.bin", "uniq none",
                          "uniq colors.txt colors.txt", "uniq -x colors.txt")


class TestRm(CommandTest):
    """Команда rm."""

    def test_files(self) -> None:
        """Удаляются все указанные файлы."""
        self.check("rm colors.txt docs/b.txt 'two words'", "")
        self.check("ls", "docs\nicon.bin")
        self.check("ls docs", "old")

    def test_recursive(self) -> None:
        """Ключ -r удаляет каталог с содержимым, пути могут вкладываться."""
        self.check("rm -r docs docs/old docs/old/a.txt", "")
        self.check_errors("ls docs")

    def test_force(self) -> None:
        """Ключ -f пропускает отсутствующие пути."""
        self.check("rm -f none colors.txt", "")
        self.check("rm -f", "")
        self.check("ls", "docs\nicon.bin\ntwo words")

    def test_errors_remove_nothing(self) -> None:
        """Если один из путей удалить нельзя, остальные не удаляются."""
        self.shell.execute("cd docs/old")
        self.check_errors(
            "rm", "rm /colors.txt none", "rm /colors.txt /docs",
            "rm -r /", "rm -rf .", "rm -r /colors.txt ..", "rm -x a.txt",
            "rm -f /docs")
        self.assertEqual(self.shell.vfs.root, TREE)

    def test_archive_is_not_changed(self) -> None:
        """После удаления архив на диске остаётся прежним."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "vfs.zip"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("a/b.txt", "text")
            before = path.read_bytes()
            self.shell.vfs = Vfs(load_zip(path))
            self.shell.execute("rm -r a")
            self.assertEqual(self.shell.vfs.root, {})
            self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
