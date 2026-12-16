"""Сеанс работы: выполняет строки и показывает ввод, вывод и ошибки."""

from collections.abc import Callable

from shell import Shell, ShellError


class Session:
    """Связывает оболочку с местом, куда выводится диалог."""

    def __init__(self, shell: Shell, write: Callable[[str], None]) -> None:
        """Принимает оболочку и функцию вывода одной строки."""
        self.shell = shell
        self.write = write

    def run(self, line: str) -> None:
        """Показывает введённую строку, выполняет её и выводит ответ."""
        self.write(self.shell.prompt + line)
        try:
            output = self.shell.execute(line)
        except ShellError as error:
            self.write(f"ошибка: {error}")
            return
        if output:
            self.write(output)
