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
