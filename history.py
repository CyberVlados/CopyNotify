# -*- coding: utf-8 -*-
import tkinter as tk
from locales import t


class HistoryWindow:
    """Вікно історії скопійованих речей."""

    def __init__(self, parent, settings, on_copy=None, lang="uk"):
        self.parent = parent
        self.settings = settings
        self.lang = lang
        self.on_copy = on_copy
        self.items = []
        self._window = None

    def set_lang(self, lang):
        self.lang = lang
        if self._window is not None:
            self._rebuild()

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
        self._build_window()

    def _build_window(self):
        colors = self._colors()
        win = tk.Toplevel(self.parent)
        win.title(t("history_title", self.lang))
        win.geometry("560x460")
        win.configure(bg=colors["bg"])
        try:
            win.attributes("-alpha", float(self.settings.get("opacity", 0.95)))
        except Exception:
            pass

        self._window = win

        frame = tk.Frame(win, bg=colors["bg"], padx=14, pady=14)
        frame.pack(fill="both", expand=True)

        lbl = tk.Label(frame, text=t("history_label", self.lang), bg=colors["bg"], fg=colors["fg"],
                       font=("Segoe UI", 12, "bold"))
        lbl.pack(anchor="w")

        list_frame = tk.Frame(frame, bg=colors["bg"])
        list_frame.pack(fill="both", expand=True, pady=(8, 12))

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
        btn_frame.pack(fill="x", pady=(4, 0))

        btn_copy = tk.Button(btn_frame, text=t("btn_copy_selected", self.lang), bg=colors["accent"],
                             fg="#ffffff", activebackground=self._accent_hover(), activeforeground="#ffffff",
                             borderwidth=0, padx=14, pady=7, font=("Segoe UI", 9),
                             command=self._copy_selected)
        btn_copy.pack(side="left", padx=(0, 8))

        btn_clear = tk.Button(btn_frame, text=t("btn_clear", self.lang), bg=colors["border"], fg=colors["fg"],
                              activebackground=self._border_hover(), activeforeground="#000000",
                              borderwidth=0, padx=14, pady=7, font=("Segoe UI", 9),
                              command=self.clear)
        btn_clear.pack(side="left")

        btn_close = tk.Button(btn_frame, text=t("btn_close", self.lang), bg=colors["bg"], fg=colors["fg"],
                              activebackground=colors["border"], activeforeground="#000000",
                              borderwidth=0, padx=14, pady=7, font=("Segoe UI", 9),
                              command=self.hide)
        btn_close.pack(side="right")

        self._refresh_list()

    def _rebuild(self):
        if self._window is not None:
            self._window.destroy()
            self._window = None
        self.show()

    def _refresh_list(self):
        self.listbox.delete(0, tk.END)
        for item in self.items:
            display = item if len(item) <= 80 else item[:77] + "…"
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

    def _accent_hover(self):
        return "#005a9e" if self.settings.get("theme", "dark") == "dark" else "#005a9e"

    def _border_hover(self):
        return "#999999" if self.settings.get("theme", "dark") == "dark" else "#bbbbbb"
