"""Тесты загрузки VFS из ZIP-архива."""

import tempfile
import unittest
import zipfile
from pathlib import Path

from session import Session
from shell import Shell
from vfs import VfsError, count_nodes, load_zip


class TestLoadZip(unittest.TestCase):
    """Чтение архива в память."""

    def setUp(self) -> None:
        """Создаёт временную папку."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "vfs.zip"

    def make(self, *entries: tuple[str, bytes]) -> Path:
        """Создаёт архив с указанными записями."""
        with zipfile.ZipFile(self.path, "w") as archive:
            for name, data in entries:
                archive.writestr(name, data)
        return self.path

    def test_tree(self) -> None:
        """Каталоги создаются и по явным записям, и по путям файлов."""
        root = load_zip(self.make(
            ("a/b/c.txt", b"text"), ("empty/", b""), ("x.bin", b"\x00\xff")))
        self.assertEqual(root, {
            "a": {"b": {"c.txt": b"text"}}, "empty": {}, "x.bin": b"\x00\xff"})
        self.assertEqual(count_nodes(root), (3, 2))

    def test_empty_archive(self) -> None:
        """Пустой архив даёт пустой корень."""
        self.assertEqual(load_zip(self.make()), {})

    def test_bad_entries(self) -> None:
        """Выход за корень и конфликт файла с каталогом — ошибки."""
        for entries in ((("../a", b""),), (("a/../../b", b""),),
                        (("a", b""), ("a/b", b"")),
                        (("a/b", b""), ("a", b""))):
            with self.subTest(entries=entries), self.assertRaises(VfsError):
                load_zip(self.make(*entries))

    def test_bad_files(self) -> None:
        """Нет файла, не архив, повреждённые данные — ошибки."""
        with self.assertRaises(VfsError):
            load_zip(self.path)
        self.path.write_text("не архив", encoding="utf-8")
        with self.assertRaises(VfsError):
            load_zip(self.path)
        data = self.make(("a.txt", b"hello")).read_bytes()
        self.path.write_bytes(data.replace(b"hello", b"jello"))
        with self.assertRaises(VfsError):
            load_zip(self.path)

    def test_session(self) -> None:
        """После ошибки загрузки сеанс продолжается с пустой VFS."""
        shown: list[str] = []
        session = Session(Shell(), shown.append)
        session.open_vfs(self.path)
        self.assertIn("ошибка: не удалось загрузить", shown[0])
        self.assertEqual(session.shell.vfs.root, {})
        session.open_vfs(self.make(("a/b", b"")))
        self.assertEqual(
            shown[1], "[vfs] загружен архив vfs.zip: каталогов 1, файлов 1")


if __name__ == "__main__":
    unittest.main()
