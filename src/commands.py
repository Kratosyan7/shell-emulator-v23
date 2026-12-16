"""Команды эмулятора для работы с VFS.

Каждая команда получает VFS и список аргументов и возвращает текст
для вывода. Ошибки сообщаются через CommandError и VfsError.
"""

import base64
from itertools import groupby

from vfs import Directory, Vfs, VfsError


class CommandError(Exception):
    """Команда вызвана с неверными аргументами."""


def parse_options(args: list[str], allowed: str) -> tuple[set[str], list[str]]:
    """Отделяет ключи от остальных аргументов.

    Ключи можно объединять (-la). После «--» все аргументы считаются
    путями, даже если начинаются с дефиса.
    """
    options: set[str] = set()
    paths: list[str] = []
    for index, arg in enumerate(args):
        if arg == "--":
            return options, paths + args[index + 1:]
        if arg.startswith("-") and arg != "-":
            unknown = set(arg[1:]) - set(allowed)
            if unknown:
                raise CommandError(f"неизвестный ключ {arg}")
            options.update(arg[1:])
        else:
            paths.append(arg)
    return options, paths


def decode_text(data: bytes) -> str | None:
    """Текст файла в UTF-8; для двоичных данных — None."""
    if b"\0" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def format_entry(name: str, node: Directory | bytes, long: bool) -> str:
    """Строка списка ls; в длинном виде с типом и размером."""
    if not long:
        return name
    if isinstance(node, dict):
        return f"d {'-':>8} {name}"
    return f"- {len(node):>8} {name}"


def list_directory(node: Directory, options: set[str]) -> str:
    """Содержимое каталога по алфавиту, по одному имени в строке."""
    return "\n".join(
        format_entry(name, node[name], "l" in options)
        for name in sorted(node)
        if "a" in options or not name.startswith("."))


def ls(vfs: Vfs, args: list[str]) -> str:
    """Показывает содержимое каталогов и сведения о файлах."""
    options, paths = parse_options(args, "al")
    files = []
    listings = []
    for path in paths or ["."]:
        _, node = vfs.find(path)
        if isinstance(node, dict):
            listing = list_directory(node, options)
            if len(paths) > 1:
                listing = f"{path}:\n{listing}".rstrip("\n")
            listings.append(listing)
        else:
            files.append(format_entry(path, node, "l" in options))
    blocks = ["\n".join(files)] if files else []
    return "\n\n".join(blocks + listings)


def cd(vfs: Vfs, args: list[str]) -> str:
    """Меняет текущий каталог, без аргумента переходит в корень."""
    _, paths = parse_options(args, "")
    if len(paths) > 1:
        raise CommandError("нужен один каталог")
    vfs.change_directory(paths[0] if paths else "/")
    return ""


def cat(vfs: Vfs, args: list[str]) -> str:
    """Выводит файлы подряд; двоичные показывает в base64."""
    options, paths = parse_options(args, "n")
    if not paths:
        raise CommandError("не указан файл")
    parts = []
    for data in [vfs.read(path) for path in paths]:
        text = decode_text(data)
        if text is None:
            text = base64.b64encode(data).decode("ascii") + "\n"
        parts.append(text)
    output = "".join(parts).removesuffix("\n")
    if "n" in options and output:
        output = "\n".join(
            f"{number:>6}  {line}"
            for number, line in enumerate(output.split("\n"), start=1))
    return output


def uniq(vfs: Vfs, args: list[str]) -> str:
    """Объединяет одинаковые строки, которые идут подряд."""
    options, paths = parse_options(args, "cdu")
    if len(paths) != 1:
        raise CommandError("нужен один файл")
    text = decode_text(vfs.read(paths[0]))
    if text is None:
        raise CommandError(f"{paths[0]}: двоичный файл")
    lines = []
    for line, group in groupby(text.splitlines()):
        count = len(list(group))
        repeated = count > 1
        if ("d" in options and not repeated) or ("u" in options and repeated):
            continue
        lines.append(f"{count:>6} {line}" if "c" in options else line)
    return "\n".join(lines)


def check_removal(vfs: Vfs, path: str, recursive: bool) -> list[str]:
    """Проверяет, что путь можно удалить, и возвращает его части."""
    names, node = vfs.find(path)
    if isinstance(node, dict) and not recursive:
        raise CommandError(f"{path}: это каталог, нужен ключ -r")
    if names == vfs.cwd[:len(names)]:
        raise CommandError(
            f"{path}: нельзя удалить текущий каталог или каталог над ним")
    return names


def rm(vfs: Vfs, args: list[str]) -> str:
    """Удаляет файлы и каталоги из памяти.

    Сначала проверяются все пути. Если хотя бы один удалить нельзя, не
    удаляется ничего.
    """
    options, paths = parse_options(args, "fr")
    if not paths and "f" not in options:
        raise CommandError("не указан путь")
    targets = []
    for path in paths:
        try:
            targets.append(check_removal(vfs, path, "r" in options))
        except VfsError:
            if "f" not in options:
                raise
    for names in targets:
        vfs.remove(names)
    return ""


COMMANDS = {"ls": ls, "cd": cd, "cat": cat, "uniq": uniq, "rm": rm}
