"""Окно эмулятора на Tkinter."""

import tkinter as tk

from session import Session
from shell import Shell

FONT = ("Courier", 11)
BACKGROUND = "#1e1e1e"
FOREGROUND = "#dcdcdc"


class Window:
    """Окно с историей диалога и строкой ввода."""

    def __init__(self, root: tk.Tk, shell: Shell) -> None:
        """Создаёт элементы окна и сеанс, который в него пишет."""
        self.root = root
        self.session = Session(shell, self.write)
        root.title(f"Эмулятор - [{shell.identity}]")
        root.configure(background=BACKGROUND)
        colors = {"background": BACKGROUND, "foreground": FOREGROUND,
                  "font": FONT}
        bottom = tk.Frame(root, background=BACKGROUND)
        bottom.pack(side="bottom", fill="x", padx=6, pady=6)
        self.prompt = tk.Label(bottom, text=shell.prompt, **colors)
        self.prompt.pack(side="left")
        self.entry = tk.Entry(bottom, insertbackground=FOREGROUND,
                              relief="flat", **colors)
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", self.submit)
        self.entry.focus_set()
        scrollbar = tk.Scrollbar(root)
        scrollbar.pack(side="right", fill="y")
        self.output = tk.Text(root, width=90, height=28, state="disabled",
                              relief="flat", padx=6, pady=6,
                              yscrollcommand=scrollbar.set, **colors)
        self.output.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.output.yview)

    def write(self, text: str) -> None:
        """Добавляет текст в конец истории диалога."""
        self.output.configure(state="normal")
        self.output.insert("end", text + "\n")
        self.output.configure(state="disabled")
        self.output.see("end")

    def submit(self, _event: tk.Event | None = None) -> None:
        """Выполняет строку из поля ввода."""
        line = self.entry.get()
        self.entry.delete(0, "end")
        self.session.run(line)
        self.refresh()

    def refresh(self) -> None:
        """Обновляет приглашение или закрывает окно после exit."""
        if self.session.shell.running:
            self.prompt.configure(text=self.session.shell.prompt)
        else:
            self.root.destroy()
