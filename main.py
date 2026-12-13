# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import messagebox

import pyperclip

from settings import load_settings, save_settings, set_autostart, is_autostart_enabled, APP_NAME, get_screen_size
from clipboard_monitor import ClipboardMonitor
from toast_window import ToastWindow
from history import HistoryWindow
from locales import t, LANGUAGES, TRANSLATIONS


# ---------------------------------------------------------------- кольори теми
THEME_COLORS = {
    "dark": {
        "bg": "#202020",
        "panel": "#2d2d2d",
        "fg": "#ffffff",
        "muted": "#a0a0a0",
        "accent": "#0078d7",
        "accent_hover": "#005a9e",
        "border": "#3d3d3d",
        "entry": "#3d3d3d",
        "tile_bg": "#333333",
        "tile_active": "#0078d7",
        "tile_text": "#ffffff",
    },
    "light": {
        "bg": "#f5f5f5",
        "panel": "#ffffff",
        "fg": "#202020",
        "muted": "#666666",
        "accent": "#0078d7",
        "accent_hover": "#005a9e",
        "border": "#e5e5e5",
        "entry": "#ffffff",
        "tile_bg": "#eaeaea",
        "tile_active": "#0078d7",
        "tile_text": "#ffffff",
    },
}


class CopyNotifyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CopyNotify")
        self.root.geometry("520x820")
        self.root.resizable(False, False)

        self.settings = load_settings()
        self.lang = self.settings.get("language", "uk")

        self.colors = THEME_COLORS[self.settings.get("theme", "dark")]
        self.root.configure(bg=self.colors["bg"])

        # --- стан ---
        self._last_text = ""
        self._active_pos = self.settings.get("position", "bottom-right")

        # --- компоненти ---
        self.history = HistoryWindow(root, self.settings, on_copy=self._copy_to_clipboard, lang=self.lang)
        self.monitor = ClipboardMonitor(
            callback=self._on_clipboard_changed,
            ignore_images=self.settings.get("ignore_images", False),
        )

        # --- інтерфейс ---
        self._build_ui()
        self._init_toast()
        self.monitor.start()

        self.root.protocol("WM_DELETE_WINDOW", self._hide_window)

    # ---------------------------------------------------------------- теми / мова
    def _theme_colors(self):
        return THEME_COLORS[self.settings.get("theme", "dark")]

    def _switch_theme(self):
        self.settings["theme"] = self.theme_var.get()
        self.colors = self._theme_colors()
        self.root.configure(bg=self.colors["bg"])
        self.save_and_apply()
        self._rebuild_ui()

    def _switch_language(self, *_):
        self.lang = self.lang_var.get()
        self.settings["language"] = self.lang
        self.history.set_lang(self.lang)
        self._rebuild_ui()

    def _rebuild_ui(self):
        """Перемалювати вікно (для зміни мови / теми)."""
        for widget in self.root.winfo_children():
            widget.destroy()
        self.colors = self._theme_colors()
        self.root.configure(bg=self.colors["bg"])
        self._build_ui()

    # ---------------------------------------------------------------- побудова UI
    def _build_ui(self):
        c = self.colors

        # ---------- заголовок ----------
        header = tk.Frame(self.root, bg=c["panel"], height=72)
        header.pack(fill="x")
        header.pack_propagate(False)

        title = tk.Label(header, text="CopyNotify", bg=c["panel"], fg=c["fg"],
                         font=("Segoe UI", 17, "bold"))
        title.pack(side="left", padx=18, pady=(16, 2))

        subtitle = tk.Label(header, text=t("app_subtitle", self.lang), bg=c["panel"], fg=c["muted"],
                            font=("Segoe UI", 9))
        subtitle.pack(side="left", padx=(0, 18), pady=(34, 0))

        # ---------- тіло ----------
        body = tk.Frame(self.root, bg=c["bg"], padx=20, pady=16)
        body.pack(fill="both", expand=True)

        # статус
        self.status_var = tk.StringVar(value=t("status_monitoring", self.lang))
        self.status_lbl = tk.Label(body, textvariable=self.status_var, bg=c["bg"], fg=c["muted"],
                                   font=("Segoe UI", 9))
        self.status_lbl.pack(anchor="w", pady=(0, 16))

        # ---------- позиція (графічний вибір) ----------
        tk.Label(body, text=t("position_label", self.lang), bg=c["bg"], fg=c["fg"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 8))

        pos_frame = tk.Frame(body, bg=c["bg"])
        pos_frame.pack(fill="x", pady=(0, 16))

        # матриця 3x3
        self.pos_tiles = {}
        positions_grid = [
            [("top-left", "pos_top_left", "↖"), ("top-center", "pos_top_center", "↑"), ("top-right", "pos_top_right", "↗")],
            [("middle-left", "pos_middle_left", "←"), ("middle-center", "pos_middle_center", "●"), ("middle-right", "pos_middle_right", "→")],
            [("bottom-left", "pos_bottom_left", "↙"), ("bottom-center", "pos_bottom_center", "↓"), ("bottom-right", "pos_bottom_right", "↘")],
        ]
        for r, row in enumerate(positions_grid):
            for cidx, (key, label_key, icon) in enumerate(row):
                tile = tk.Frame(pos_frame, bg=c["tile_bg"], width=96, height=72, highlightbackground=c["border"],
                                highlightthickness=1, cursor="hand2")
                tile.grid(row=r, column=cidx, padx=4, pady=4)
                tile.grid_propagate(False)
                tile.pack_propagate(False)

                inner = tk.Frame(tile, bg=c["tile_bg"])
                inner.place(relx=0.5, rely=0.5, anchor="center")

                lbl_icon = tk.Label(inner, text=icon, bg=c["tile_bg"], fg=c["tile_text"],
                                    font=("Segoe UI", 16))
                lbl_icon.pack()

                lbl_txt = tk.Label(inner, text=t(label_key, self.lang), bg=c["tile_bg"], fg=c["tile_text"],
                                   font=("Segoe UI", 8), wraplength=76, justify="center")
                lbl_txt.pack()

                def make_handler(k=key, tw=tile):
                    return lambda _: self._select_position(k, tw)

                tile.bind("<Button-1>", make_handler())
                inner.bind("<Button-1>", make_handler())
                lbl_icon.bind("<Button-1>", make_handler())
                lbl_txt.bind("<Button-1>", make_handler())

                self.pos_tiles[key] = tile
        self._refresh_pos_tiles()

        # ---------- тривалість ----------
        tk.Label(body, text=t("duration_label", self.lang), bg=c["bg"], fg=c["fg"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(12, 4))

        dur_row = tk.Frame(body, bg=c["bg"])
        dur_row.pack(anchor="w", pady=(0, 8))
        self.duration_var = tk.IntVar(value=int(self.settings.get("toast_duration", 4)))
        tk.Scale(dur_row, from_=1, to=30, orient="horizontal", variable=self.duration_var,
                 command=lambda _: self._save_live(), bg=c["bg"], fg=c["fg"], troughcolor=c["panel"],
                 highlightthickness=0, length=220, font=("Segoe UI", 9)).pack(side="left")
        tk.Label(dur_row, text=" сек", bg=c["bg"], fg=c["muted"], font=("Segoe UI", 9)).pack(side="left", padx=(8, 0))

        # ---------- ширина ----------
        tk.Label(body, text=t("width_label", self.lang), bg=c["bg"], fg=c["fg"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(12, 4))

        width_row = tk.Frame(body, bg=c["bg"])
        width_row.pack(anchor="w", pady=(0, 8))
        self.width_var = tk.IntVar(value=int(self.settings.get("toast_width", 360)))
        tk.Scale(width_row, from_=250, to=550, orient="horizontal", variable=self.width_var,
                 command=lambda _: self._save_live(), bg=c["bg"], fg=c["fg"], troughcolor=c["panel"],
                 highlightthickness=0, length=220, font=("Segoe UI", 9)).pack(side="left")
        tk.Label(width_row, text=" пкс", bg=c["bg"], fg=c["muted"], font=("Segoe UI", 9)).pack(side="left", padx=(8, 0))

        # ---------- розмір шрифту ----------
        tk.Label(body, text=t("font_size_label", self.lang), bg=c["bg"], fg=c["fg"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(12, 4))

        font_row = tk.Frame(body, bg=c["bg"])
        font_row.pack(anchor="w", pady=(0, 8))
        self.font_var = tk.IntVar(value=int(self.settings.get("font_size", 11)))
        tk.Scale(font_row, from_=8, to=24, orient="horizontal", variable=self.font_var,
                 command=lambda _: self._save_live(), bg=c["bg"], fg=c["fg"], troughcolor=c["panel"],
                 highlightthickness=0, length=220, font=("Segoe UI", 9)).pack(side="left")
        tk.Label(font_row, text=" пт", bg=c["bg"], fg=c["muted"], font=("Segoe UI", 9)).pack(side="left", padx=(8, 0))

        # ---------- прозорість ----------
        tk.Label(body, text=t("opacity_label", self.lang), bg=c["bg"], fg=c["fg"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(12, 4))

        op_row = tk.Frame(body, bg=c["bg"])
        op_row.pack(anchor="w", pady=(0, 8))
        self.opacity_var = tk.DoubleVar(value=float(self.settings.get("opacity", 0.95)))
        tk.Scale(op_row, from_=0.4, to=1.0, resolution=0.05, orient="horizontal",
                 variable=self.opacity_var, command=lambda _: self._save_live(),
                 bg=c["bg"], fg=c["fg"], troughcolor=c["panel"], highlightthickness=0,
                 length=220).pack(side="left")

        # ---------- тема ----------
        tk.Label(body, text=t("theme_label", self.lang), bg=c["bg"], fg=c["fg"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(12, 4))

        theme_row = tk.Frame(body, bg=c["bg"])
        theme_row.pack(anchor="w", pady=(0, 8))
        self.theme_var = tk.StringVar(value=self.settings.get("theme", "dark"))
        tk.Radiobutton(theme_row, text="Темна", variable=self.theme_var, value="dark",
                       bg=c["bg"], fg=c["fg"], selectcolor=c["panel"], activebackground=c["bg"],
                       activeforeground=c["fg"], font=("Segoe UI", 9), command=self._switch_theme).pack(side="left", padx=(0, 16))
        tk.Radiobutton(theme_row, text="Світла", variable=self.theme_var, value="light",
                       bg=c["bg"], fg=c["fg"], selectcolor=c["panel"], activebackground=c["bg"],
                       activeforeground=c["fg"], font=("Segoe UI", 9), command=self._switch_theme).pack(side="left")

        # ---------- мова ----------
        tk.Label(body, text=t("language_label", self.lang), bg=c["bg"], fg=c["fg"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(12, 4))

        lang_row = tk.Frame(body, bg=c["bg"])
        lang_row.pack(anchor="w", pady=(0, 16))
        self.lang_var = tk.StringVar(value=self.lang)
        for code, name in LANGUAGES.items():
            tk.Radiobutton(lang_row, text=name, variable=self.lang_var, value=code,
                           bg=c["bg"], fg=c["fg"], selectcolor=c["panel"], activebackground=c["bg"],
                           activeforeground=c["fg"], font=("Segoe UI", 9),
                           command=self._switch_language).pack(side="left", padx=(0, 16))

        # ---------- автозапуск ----------
        ast_row = tk.Frame(body, bg=c["bg"])
        ast_row.pack(anchor="w", pady=(4, 16))
        self.autostart_var = tk.BooleanVar(value=is_autostart_enabled())
        tk.Checkbutton(ast_row, text=t("autostart_label", self.lang), variable=self.autostart_var,
                       bg=c["bg"], fg=c["fg"], selectcolor=c["panel"], activebackground=c["bg"],
                       activeforeground=c["fg"], font=("Segoe UI", 9), command=self._toggle_autostart).pack(side="left")

        # ---------- кнопки ----------
        btn_frame = tk.Frame(body, bg=c["bg"])
        btn_frame.pack(fill="x", pady=(4, 0))

        tk.Button(btn_frame, text=t("btn_history", self.lang), bg=c["accent"], fg="#ffffff",
                  activebackground=c["accent_hover"], activeforeground="#ffffff",
                  borderwidth=0, padx=14, pady=7, font=("Segoe UI", 9, "bold"),
                  command=self.history.show).pack(side="left", padx=(0, 8))

        tk.Button(btn_frame, text=t("btn_save", self.lang), bg=c["panel"], fg=c["fg"],
                  activebackground=c["border"], activeforeground="#000000",
                  borderwidth=0, padx=14, pady=7, font=("Segoe UI", 9),
                  command=self.save_and_apply).pack(side="left", padx=(0, 8))

        tk.Button(btn_frame, text=t("btn_test", self.lang), bg=c["panel"], fg=c["fg"],
                  activebackground=c["border"], activeforeground="#000000",
                  borderwidth=0, padx=14, pady=7, font=("Segoe UI", 9),
                  command=self._test_toast).pack(side="left")

    # ---------------------------------------------------------------- позиція
    def _select_position(self, key, tile):
        self._active_pos = key
        self.settings["position"] = key
        self._refresh_pos_tiles()
        self._save_live()

    def _refresh_pos_tiles(self):
        active = self._active_pos
        for key, tile in self.pos_tiles.items():
            if key == active:
                tile.configure(highlightbackground=self.colors["accent"], highlightthickness=3)
            else:
                tile.configure(highlightbackground=self.colors["border"], highlightthickness=1)

    # ---------------------------------------------------------------- toast
    def _init_toast(self):
        self.toast = ToastWindow(
            self.root,
            position=self.settings.get("position", "bottom-right"),
            duration=int(self.settings.get("toast_duration", 4)),
            opacity=float(self.settings.get("opacity", 0.95)),
            font_size=int(self.settings.get("font_size", 11)),
            theme=self.settings.get("theme", "dark"),
            width=int(self.settings.get("toast_width", 360)),
            max_preview_chars=int(self.settings.get("max_preview_chars", 200)),
            get_text=lambda: self._last_text,
        )

    def _on_clipboard_changed(self, text):
        self._last_text = text
        self.root.after(0, lambda: self.history.add(text))
        self.root.after(0, lambda: self.toast.show(text))
        short = text if len(text) <= 40 else text[:37] + "…"
        self.root.after(0, lambda: self.status_var.set(t("status_last", self.lang, short)))

    def _copy_to_clipboard(self, text):
        try:
            pyperclip.copy(text)
            self.status_var.set("Скопійовано з історії" if self.lang == "uk" else "Copied from history")
            self.root.after(1500, lambda: self.status_var.set(t("status_monitoring", self.lang)))
        except Exception as e:
            messagebox.showerror("Помилка" if self.lang == "uk" else "Error",
                                 f"Не вдалося скопіювати: {e}" if self.lang == "uk" else f"Failed to copy: {e}")

    def _test_toast(self):
        self.toast.show(t("toast_test", self.lang))

    # ---------------------------------------------------------------- збереження / автозапуск
    def _collect_settings(self):
        self.settings["position"] = self._active_pos
        self.settings["toast_duration"] = int(self.duration_var.get())
        self.settings["toast_width"] = int(self.width_var.get())
        self.settings["font_size"] = int(self.font_var.get())
        self.settings["opacity"] = round(float(self.opacity_var.get()), 2)
        self.settings["theme"] = self.theme_var.get()
        self.settings["language"] = self.lang

    def _save_live(self):
        self._collect_settings()
        save_settings(self.settings)
        if self.toast:
            self.toast.position = self.settings.get("position", "bottom-right")
            self.toast.duration = int(self.settings.get("toast_duration", 4))
            self.toast.opacity = float(self.settings.get("opacity", 0.95))
            self.toast.font_size = int(self.settings.get("font_size", 11))
            self.toast.theme = self.settings.get("theme", "dark")
            self.toast.width = int(self.settings.get("toast_width", 360))

    def save_and_apply(self):
        self._collect_settings()
        save_settings(self.settings)
        self._init_toast()
        self.status_var.set(t("status_saved", self.lang))
        self.root.after(1500, lambda: self.status_var.set(t("status_monitoring", self.lang)))

    def _toggle_autostart(self):
        ok = set_autostart(bool(self.autostart_var.get()))
        if ok:
            self.settings["autostart"] = bool(self.autostart_var.get())
            save_settings(self.settings)
        else:
            messagebox.showerror(
                "Помилка" if self.lang == "uk" else "Error",
                t("error_autostart", self.lang),
            )
            self.autostart_var.set(not self.autostart_var.get())

    def _hide_window(self):
        self.root.withdraw()


def main():
    root = tk.Tk()
    app = CopyNotifyApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
