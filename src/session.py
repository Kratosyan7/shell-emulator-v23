"""Сеанс работы: выполняет строки и показывает ввод, вывод и ошибки."""

from collections.abc import Callable
from pathlib import Path

from journal import Journal, JournalError
from shell import Shell, ShellError
from vfs import Vfs, VfsError, count_nodes, load_zip

COMMENT = "#"


class Session:
    """Связывает оболочку с окном и лог-файлом."""

    def __init__(self, shell: Shell, write: Callable[[str], None]) -> None:
        """Принимает оболочку и функцию вывода одной строки."""
        self.shell = shell
        self.write = write
        self.journal: Journal | None = None

    def open_vfs(self, path: Path) -> None:
        """Загружает VFS; при ошибке остаётся пустая."""
        try:
            self.shell.vfs = Vfs(load_zip(path))
        except VfsError as error:
            self.write(f"ошибка: {error}")
            return
        directories, files = count_nodes(self.shell.vfs.root)
        self.write(f"[vfs] загружен архив {path.name}: "
                   f"каталогов {directories}, файлов {files}")

    def open_journal(self, path: Path) -> None:
        """Включает запись команд в лог-файл."""
        try:
            self.journal = Journal(path)
        except JournalError as error:
            self.write(f"ошибка: {error}")

    def run(self, line: str) -> bool:
        """Показывает строку, выполняет её; False, если была ошибка."""
        self.write(self.shell.prompt + line)
        message = ""
        try:
            output = self.shell.execute(line)
        except ShellError as error:
            message = str(error)
            output = f"ошибка: {message}"
        if output:
            self.write(output)
        if line.strip():
            self.record(line, message)
        return not message

    def record(self, line: str, message: str) -> None:
        """Пишет событие в лог-файл, если он включён."""
        if self.journal is None:
            return
        try:
            self.journal.record(line, message)
        except JournalError as error:
            self.write(f"ошибка: {error}")

    def run_script(self, path: Path) -> None:
        """Выполняет стартовый скрипт; строки с ошибками пропускаются."""
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError) as error:
            self.write(f"ошибка: стартовый скрипт не читается: {error}")
            return
        for number, line in enumerate(lines, start=1):
            if not line.strip() or line.lstrip().startswith(COMMENT):
                continue
            if not self.run(line):
                self.write(f"[скрипт] ошибка в строке {number} "
                           f"файла {path.name}, строка пропущена")
            if not self.shell.running:
                return
