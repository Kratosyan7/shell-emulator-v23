"""Точка входа эмулятора."""

import tkinter as tk

from shell import Shell
from window import Window


def main() -> None:
    """Открывает окно эмулятора и ждёт его закрытия."""
    root = tk.Tk()
    Window(root, Shell())
    root.mainloop()


if __name__ == "__main__":
    main()
