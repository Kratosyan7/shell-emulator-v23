"""Точка входа эмулятора."""

import tkinter as tk

from options import build_parser, describe
from shell import Shell
from window import Window


def main() -> None:
    """Открывает окно, применяет параметры запуска и ждёт закрытия."""
    options = build_parser().parse_args()
    root = tk.Tk()
    window = Window(root, Shell())
    window.write(describe(options))
    if options.vfs:
        window.session.open_vfs(options.vfs)
    if options.log:
        window.session.open_journal(options.log)
    if options.script:
        window.session.run_script(options.script)
    window.refresh()
    root.mainloop()


if __name__ == "__main__":
    main()
