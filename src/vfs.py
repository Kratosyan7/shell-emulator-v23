"""Виртуальная файловая система в памяти, источник — ZIP-архив.

Каталог хранится как словарь «имя — узел», файл — как байты. Архив
читается один раз при запуске и больше не используется: на диск ничего
не распаковывается, сам архив не меняется.
"""

import zipfile
import zlib
from pathlib import Path

Directory = dict[str, "Directory | bytes"]
SPECIAL_NAMES = (".", "..")
ZIP_ERRORS = (OSError, zipfile.BadZipFile, zlib.error, EOFError,
              RuntimeError, NotImplementedError)


class VfsError(Exception):
    """Архив нельзя загрузить или путь нельзя использовать."""


def add_directory(root: Directory, parts: list[str]) -> Directory:
    """Возвращает каталог по частям пути, создаёт недостающие."""
    node = root
    for part in parts:
        node = node.setdefault(part, {})
        if not isinstance(node, dict):
            raise VfsError(f"{part!r} — одновременно файл и каталог")
    return node


def read_entry(root: Directory, archive: zipfile.ZipFile,
               info: zipfile.ZipInfo) -> None:
    """Добавляет в дерево одну запись архива."""
    parts = [part for part in info.filename.split("/") if part]
    if any(part in SPECIAL_NAMES for part in parts):
        raise VfsError(f"недопустимый путь {info.filename!r}")
    if info.is_dir():
        add_directory(root, parts)
        return
    parent = add_directory(root, parts[:-1])
    if parts[-1] in parent:
        raise VfsError(f"повторяется путь {info.filename!r}")
    parent[parts[-1]] = archive.read(info)


def load_zip(path: Path) -> Directory:
    """Читает архив целиком в память и возвращает корневой каталог."""
    root: Directory = {}
    try:
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                read_entry(root, archive, info)
    except (*ZIP_ERRORS, VfsError) as error:
        raise VfsError(f"не удалось загрузить {path}: {error}") from error
    return root


def count_nodes(root: Directory) -> tuple[int, int]:
    """Считает каталоги (без корня) и файлы."""
    directories = files = 0
    queue = [root]
    while queue:
        for node in queue.pop().values():
            if isinstance(node, dict):
                directories += 1
                queue.append(node)
            else:
                files += 1
    return directories, files


class Vfs:
    """Дерево каталогов и текущий каталог."""

    def __init__(self, root: Directory | None = None) -> None:
        """Принимает корневой каталог, по умолчанию пустой."""
        self.root = {} if root is None else root
        self.cwd: list[str] = []

    @property
    def location(self) -> str:
        """Абсолютный путь текущего каталога."""
        return "/" + "/".join(self.cwd)

    def find(self, path: str) -> tuple[list[str], Directory | bytes]:
        """Возвращает части абсолютного пути и найденный узел."""
        if not path:
            raise VfsError("пустой путь")
        names = [] if path.startswith("/") else list(self.cwd)
        nodes = [self.root]
        for name in names:
            nodes.append(nodes[-1][name])
        for part in path.strip("/").split("/"):
            if not isinstance(nodes[-1], dict):
                raise VfsError(f"{path}: не каталог")
            if part == "..":
                del names[-1:]
                nodes = nodes[:len(names) + 1]
            elif part not in ("", "."):
                if part not in nodes[-1]:
                    raise VfsError(f"{path}: нет такого файла или каталога")
                names.append(part)
                nodes.append(nodes[-1][part])
        if path.endswith("/") and not isinstance(nodes[-1], dict):
            raise VfsError(f"{path}: не каталог")
        return names, nodes[-1]

    def read(self, path: str) -> bytes:
        """Возвращает содержимое файла."""
        _, node = self.find(path)
        if isinstance(node, dict):
            raise VfsError(f"{path}: это каталог")
        return node

    def change_directory(self, path: str) -> None:
        """Меняет текущий каталог."""
        names, node = self.find(path)
        if not isinstance(node, dict):
            raise VfsError(f"{path}: не каталог")
        self.cwd = names

    def remove(self, names: list[str]) -> None:
        """Удаляет узел из дерева в памяти; архив не меняется."""
        parent = self.root
        for name in names[:-1]:
            parent = parent.get(name, {})
        parent.pop(names[-1], None)
