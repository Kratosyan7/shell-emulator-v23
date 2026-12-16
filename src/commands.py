"""Команды эмулятора. Пока это заглушки: печатают имя и аргументы."""


def ls(args: list[str]) -> str:
    """Заглушка команды ls."""
    return f"ls {args}"


def cd(args: list[str]) -> str:
    """Заглушка команды cd."""
    return f"cd {args}"


COMMANDS = {"ls": ls, "cd": cd}
