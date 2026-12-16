"""Оболочка: разбор строки, поиск и выполнение команды."""

import getpass
import os
import socket

from commands import COMMANDS, CommandError
from parser import ParseError, split_line
from vfs import Vfs, VfsError


class ShellError(Exception):
    """Ошибка выполнения команды, текст показывается пользователю."""


class Shell:
    """Состояние сеанса: пользователь, узел, VFS и признак работы."""

    def __init__(self) -> None:
        """Берёт имя пользователя и узла из реальной ОС."""
        self.identity = f"{getpass.getuser()}@{socket.gethostname()}"
        self.vfs = Vfs()
        self.running = True

    @property
    def prompt(self) -> str:
        """Приглашение к вводу."""
        return f"{self.identity}:{self.vfs.location}$ "

    def execute(self, line: str) -> str:
        """Выполняет строку и возвращает вывод команды."""
        try:
            words = split_line(line, os.environ)
        except ParseError as error:
            raise ShellError(str(error)) from error
        if not words:
            return ""
        name, *args = words
        if name == "exit":
            return self.exit(args)
        if name not in COMMANDS:
            raise ShellError(f"{name}: команда не найдена")
        try:
            return COMMANDS[name](self.vfs, args)
        except (CommandError, VfsError) as error:
            raise ShellError(f"{name}: {error}") from error

    def exit(self, args: list[str]) -> str:
        """Завершает сеанс."""
        if args:
            raise ShellError("exit: команда не принимает аргументы")
        self.running = False
        return ""
