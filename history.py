import tkinter as tk
from tkinter import ttk


class HistoryWindow:
    """Вікно історії скопійованих речей."""

    def __init__(self, parent, settings, on_copy=None):
        self.parent = parent
        self.settings = settings
        self.on_copy = on_copy
        self.items = []  # список рядків
        self._window = None

    def add(self, text):
        if text in self.items:
            self.items.remove(text)
        self.items.insert(0, text)
        max_h = int(self.settings.get("max_history", 50))
        self.items = self.items[:max_h]
        if self._window is not None:
            self._refresh_list()

    def show(self):
        if self._window is not None:
            try:
                self._window.lift()
                self._window.focus_force()
                return
            except Exception:
                pass

        colors = self._colors()
        win = tk.Toplevel(self.parent)
        win.title("CopyNotify — Історія")
        win.geometry("520x420")
        win.configure(bg=colors["bg"])
        try:
            win.attributes("-alpha", float(self.settings.get("opacity", 0.95)))
        except Exception:
            pass

        self._window = win

        frame = tk.Frame(win, bg=colors["bg"], padx=10, pady=10)
        frame.pack(fill="both", expand=True)

        lbl = tk.Label(frame, text="Скопійоване", bg=colors["bg"], fg=colors["fg"],
                       font=("Segoe UI", 11, "bold"))
        lbl.pack(anchor="w")

        list_frame = tk.Frame(frame, bg=colors["bg"])
        list_frame.pack(fill="both", expand=True, pady=(5, 10))

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        self.listbox = tk.Listbox(list_frame, bg=colors["entry_bg"], fg=colors["fg"],
                                  selectbackground=colors["accent"], selectforeground="#ffffff",
                                  font=("Segoe UI", 10), yscrollcommand=scrollbar.set,
                                  borderwidth=0, highlightthickness=0, activestyle="none")
        self.listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.listbox.yview)
        self.listbox.bind("<Double-Button-1>", self._on_double_click)
        self.listbox.bind("<Return>", self._on_double_click)

        btn_frame = tk.Frame(frame, bg=colors["bg"])
        btn_frame.pack(fill="x", pady=(5, 0))

        btn_copy = tk.Button(btn_frame, text="Скопіювати обране", bg=colors["accent"],
                             fg="#ffffff", activebackground="#005a9e", activeforeground="#ffffff",
                             borderwidth=0, padx=12, pady=6, font=("Segoe UI", 9),
                             command=self._copy_selected)
        btn_copy.pack(side="left", padx=(0, 8))

        btn_clear = tk.Button(btn_frame, text="Очистити", bg=colors["border"], fg=colors["fg"],
                              activebackground="#999999", activeforeground="#ffffff",
                              borderwidth=0, padx=12, pady=6, font=("Segoe UI", 9),
                              command=self.clear)
        btn_clear.pack(side="left")

        btn_close = tk.Button(btn_frame, text="Закрити", bg=colors["bg"], fg=colors["fg"],
                              activebackground=colors["border"], activeforeground="#000000",
                              borderwidth=0, padx=12, pady=6, font=("Segoe UI", 9),
                              command=self.hide)
        btn_close.pack(side="right")

        self._refresh_list()

    def _refresh_list(self):
        self.listbox.delete(0, tk.END)
        for item in self.items:
            display = item if len(item) <= 80 else item[:77] + "..."
            self.listbox.insert(tk.END, display)
        if self.items:
            self.listbox.selection_set(0)

    def _on_double_click(self, event):
        self._copy_selected()

    def _copy_selected(self):
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        text = self.items[idx]
        if self.on_copy:
            self.on_copy(text)

    def clear(self):
        self.items.clear()
        self._refresh_list()

    def hide(self):
        if self._window is not None:
            try:
                self._window.destroy()
            except Exception:
                pass
            self._window = None

    def _colors(self):
        theme = self.settings.get("theme", "dark")
        if theme == "dark":
            return {
                "bg": "#2d2d2d",
                "fg": "#ffffff",
                "entry_bg": "#3d3d3d",
                "accent": "#0078d7",
                "border": "#444444",
            }
        return {
            "bg": "#f5f5f5",
            "fg": "#000000",
            "entry_bg": "#ffffff",
            "accent": "#0078d7",
            "border": "#cccccc",
        }
