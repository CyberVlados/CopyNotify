# -*- coding: utf-8 -*-
import sys
import tkinter as tk
from tkinter import messagebox

import pyperclip

from settings import load_settings, save_settings, set_autostart, is_autostart_enabled
from clipboard_monitor import ClipboardMonitor
from toast_window import ToastWindow
from history import HistoryWindow
from tray import TrayIcon
from locales import t, LANGUAGES


# ---------------------------------------------------------------- кольори теми
THEME_COLORS = {
    "dark": {
        "bg": "#18181b",
        "panel": "#27272a",
        "fg": "#fafafa",
        "muted": "#a1a1aa",
        "accent": "#0078d7",
        "accent_hover": "#005a9e",
        "border": "#3f3f46",
        "card": "#27272a",
        "tile_bg": "#3f3f46",
        "tile_active": "#0078d7",
        "tile_text": "#ffffff",
    },
    "light": {
        "bg": "#fafafa",
        "panel": "#ffffff",
        "fg": "#18181b",
        "muted": "#71717a",
        "accent": "#0078d7",
        "accent_hover": "#005a9e",
        "border": "#e4e4e7",
        "card": "#ffffff",
        "tile_bg": "#e4e4e7",
        "tile_active": "#0078d7",
        "tile_text": "#ffffff",
    },
}


class CopyNotifyApp:
    def __init__(self, root, start_tray=False):
        self.root = root
        self.root.title("CopyNotify")
        self.root.geometry("480x700")
        self.root.resizable(False, False)

        self.settings = load_settings()
        self.lang = self.settings.get("language", "uk")

        self.colors = THEME_COLORS[self.settings.get("theme", "dark")]
        self.root.configure(bg=self.colors["bg"])

        # --- стан ---
        self._last_text = ""
        self._active_pos = self.settings.get("position", "bottom-right")
        self.start_tray = start_tray

        # --- компоненти ---
        self.history = HistoryWindow(root, self.settings, on_copy=self._copy_to_clipboard, lang=self.lang)
        self.monitor = ClipboardMonitor(
            callback=self._on_clipboard_changed,
            ignore_images=self.settings.get("ignore_images", False),
        )
        self.tray = TrayIcon(self)

        # --- інтерфейс (прокручуваний) ---
        self._build_scrollable_ui()
        self._init_toast()
        self.monitor.start()

        # якщо запускаємо в треї — ховаємо вікно одразу
        if self.start_tray and self.tray.available:
            self.root.withdraw()
            import threading
            threading.Thread(target=self.tray.run, daemon=True).start()
        else:
            # при закритті хрестиком — ховаємо в трей, а не завершуємо
            self.root.protocol("WM_DELETE_WINDOW", self._hide_to_tray)

    # ---------------------------------------------------------------- теми / мова
    def _theme_colors(self):
        return THEME_COLORS[self.settings.get("theme", "dark")]

    def _switch_theme(self):
        self.settings["theme"] = self.theme_var.get()
        self.colors = self._theme_colors()
        self.root.configure(bg=self.colors["bg"])
        self.canvas.configure(bg=self.colors["bg"])
        self.save_and_apply()
        self._rebuild_ui()

    def _switch_language(self, *_):
        self.lang = self.lang_var.get()
        self.settings["language"] = self.lang
        self.history.set_lang(self.lang)
        self._rebuild_ui()

    def _rebuild_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        self.colors = self._theme_colors()
        self.root.configure(bg=self.colors["bg"])
        self._build_scrollable_ui()

    # ---------------------------------------------------------------- прокручуваний UI
    def _build_scrollable_ui(self):
        c = self.colors

        self.canvas = tk.Canvas(self.root, bg=c["bg"], highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.root, command=self.canvas.yview, width=12)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.body = tk.Frame(self.canvas, bg=c["bg"])
        self.body_id = self.canvas.create_window((0, 0), window=self.body, anchor="nw")

        def on_configure(_):
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))

        def on_canvas_resize(event):
            self.canvas.itemconfig(self.body_id, width=event.width)

        self.body.bind("<Configure>", on_configure)
        self.canvas.bind("<Configure>", on_canvas_resize)

        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)

        self._build_ui_content()

    def _build_ui_content(self):
        c = self.colors
        body = self.body

        # ---------- заголовок ----------
        header = tk.Frame(body, bg=c["panel"], height=70)
        header.pack(fill="x", pady=(0, 20))
        header.pack_propagate(False)

        try:
            self._icon_img = tk.PhotoImage(file="assets/icon_64.png")
            icon_lbl = tk.Label(header, image=self._icon_img, bg=c["panel"])
            icon_lbl.image = self._icon_img
            icon_lbl.pack(side="left", padx=(16, 10), pady=12)
        except Exception:
            pass

        title = tk.Label(header, text="CopyNotify", bg=c["panel"], fg=c["fg"],
                         font=("Segoe UI", 17, "bold"))
        title.pack(side="left", pady=(18, 2), anchor="w")

        subtitle = tk.Label(header, text=t("app_subtitle", self.lang), bg=c["panel"], fg=c["muted"],
                            font=("Segoe UI", 9))
        subtitle.pack(side="left", pady=(46, 0))

        # ---------- статус ----------
        status_card = tk.Frame(body, bg=c["card"], padx=16, pady=12, highlightbackground=c["border"],
                               highlightthickness=1)
        status_card.pack(fill="x", padx=0, pady=(0, 16))

        self.status_var = tk.StringVar(value=t("status_monitoring", self.lang))
        self.status_lbl = tk.Label(status_card, textvariable=self.status_var, bg=c["card"], fg=c["muted"],
                                   font=("Segoe UI", 9, "italic"))
        self.status_lbl.pack(anchor="w")

        # ---------- позиція (графічний вибір) ----------
        pos_card = tk.Frame(body, bg=c["card"], padx=18, pady=16, highlightbackground=c["border"],
                            highlightthickness=1)
        pos_card.pack(fill="x", pady=(0, 16))

        tk.Label(pos_card, text=t("position_label", self.lang), bg=c["card"], fg=c["fg"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 12))

        pos_frame = tk.Frame(pos_card, bg=c["card"])
        pos_frame.pack(fill="x")

        self.pos_tiles = {}
        positions_grid = [
            [("top-left", "pos_top_left", "↖"), ("top-center", "pos_top_center", "↑"), ("top-right", "pos_top_right", "↗")],
            [("middle-left", "pos_middle_left", "←"), ("middle-center", "pos_middle_center", "●"), ("middle-right", "pos_middle_right", "→")],
            [("bottom-left", "pos_bottom_left", "↙"), ("bottom-center", "pos_bottom_center", "↓"), ("bottom-right", "pos_bottom_right", "↘")],
        ]
        for r, row in enumerate(positions_grid):
            row_fr = tk.Frame(pos_frame, bg=c["card"])
            row_fr.pack(pady=4)
            for key, label_key, icon in row:
                tile = tk.Frame(row_fr, bg=c["tile_bg"], width=100, height=70, highlightbackground=c["border"],
                                highlightthickness=1, cursor="hand2")
                tile.pack(side="left", padx=5)
                tile.pack_propagate(False)

                inner = tk.Frame(tile, bg=c["tile_bg"])
                inner.place(relx=0.5, rely=0.5, anchor="center")

                lbl_icon = tk.Label(inner, text=icon, bg=c["tile_bg"], fg=c["tile_text"],
                                    font=("Segoe UI", 18))
                lbl_icon.pack()

                lbl_txt = tk.Label(inner, text=t(label_key, self.lang), bg=c["tile_bg"], fg=c["tile_text"],
                                   font=("Segoe UI", 8, "bold"), wraplength=82, justify="center")
                lbl_txt.pack()

                def make_handler(k=key, tw=tile):
                    return lambda _: self._select_position(k, tw)

                for w in (tile, inner, lbl_icon, lbl_txt):
                    w.bind("<Button-1>", make_handler())

                self.pos_tiles[key] = tile
        self._refresh_pos_tiles()

        # ---------- тривалість ----------
        dur_card = tk.Frame(body, bg=c["card"], padx=16, pady=12, highlightbackground=c["border"],
                            highlightthickness=1)
        dur_card.pack(fill="x", pady=(0, 12))

        tk.Label(dur_card, text=t("duration_label", self.lang), bg=c["card"], fg=c["fg"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 8))

        self.duration_var = tk.IntVar(value=int(self.settings.get("toast_duration", 4)))
        dur_row = tk.Frame(dur_card, bg=c["card"])
        dur_row.pack(fill="x")
        tk.Scale(dur_row, from_=1, to=30, orient="horizontal", variable=self.duration_var,
                 command=lambda _: self._save_live(), bg=c["card"], fg=c["fg"], troughcolor=c["panel"],
                 highlightthickness=0, length=320, font=("Segoe UI", 9), showvalue=0).pack(side="left")
        self.dur_val_lbl = tk.Label(dur_row, text=f"{self.duration_var.get()} сек", bg=c["card"], fg=c["muted"],
                                    font=("Segoe UI", 9))
        self.dur_val_lbl.pack(side="left", padx=(10, 0))

        # ---------- прозорість ----------
        op_card = tk.Frame(body, bg=c["card"], padx=16, pady=12, highlightbackground=c["border"],
                           highlightthickness=1)
        op_card.pack(fill="x", pady=(0, 16))

        tk.Label(op_card, text=t("opacity_label", self.lang), bg=c["card"], fg=c["fg"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 8))

        self.opacity_var = tk.DoubleVar(value=float(self.settings.get("opacity", 0.95)))
        op_row = tk.Frame(op_card, bg=c["card"])
        op_row.pack(fill="x")
        tk.Scale(op_row, from_=0.4, to=1.0, resolution=0.05, orient="horizontal",
                 variable=self.opacity_var, command=lambda _: self._save_live(),
                 bg=c["card"], fg=c["fg"], troughcolor=c["panel"], highlightthickness=0,
                 length=320).pack(side="left")
        self.op_val_lbl = tk.Label(op_row, text=f"{self.opacity_var.get():.2f}", bg=c["card"], fg=c["muted"],
                                   font=("Segoe UI", 9))
        self.op_val_lbl.pack(side="left", padx=(10, 0))

        # ---------- тема ----------
        theme_card = tk.Frame(body, bg=c["card"], padx=16, pady=12, highlightbackground=c["border"],
                              highlightthickness=1)
        theme_card.pack(fill="x", pady=(0, 12))

        tk.Label(theme_card, text=t("theme_label", self.lang), bg=c["card"], fg=c["fg"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 8))

        self.theme_var = tk.StringVar(value=self.settings.get("theme", "dark"))
        theme_row = tk.Frame(theme_card, bg=c["card"])
        theme_row.pack(anchor="w")
        tk.Radiobutton(theme_row, text="Темна", variable=self.theme_var, value="dark",
                       bg=c["card"], fg=c["fg"], selectcolor=c["panel"], activebackground=c["card"],
                       activeforeground=c["fg"], font=("Segoe UI", 9), command=self._switch_theme).pack(side="left", padx=(0, 18))
        tk.Radiobutton(theme_row, text="Світла", variable=self.theme_var, value="light",
                       bg=c["card"], fg=c["fg"], selectcolor=c["panel"], activebackground=c["card"],
                       activeforeground=c["fg"], font=("Segoe UI", 9), command=self._switch_theme).pack(side="left")

        # ---------- мова ----------
        lang_card = tk.Frame(body, bg=c["card"], padx=16, pady=12, highlightbackground=c["border"],
                             highlightthickness=1)
        lang_card.pack(fill="x", pady=(0, 16))

        tk.Label(lang_card, text=t("language_label", self.lang), bg=c["card"], fg=c["fg"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 8))

        self.lang_var = tk.StringVar(value=self.lang)
        lang_row = tk.Frame(lang_card, bg=c["card"])
        lang_row.pack(anchor="w")
        for code, name in LANGUAGES.items():
            tk.Radiobutton(lang_row, text=name, variable=self.lang_var, value=code,
                           bg=c["card"], fg=c["fg"], selectcolor=c["panel"], activebackground=c["card"],
                           activeforeground=c["fg"], font=("Segoe UI", 9),
                           command=self._switch_language).pack(side="left", padx=(0, 18))

        # ---------- автозапуск ----------
        ast_card = tk.Frame(body, bg=c["card"], padx=16, pady=12, highlightbackground=c["border"],
                            highlightthickness=1)
        ast_card.pack(fill="x", pady=(0, 16))

        self.autostart_var = tk.BooleanVar(value=is_autostart_enabled())
        tk.Checkbutton(ast_card, text=t("autostart_label", self.lang), variable=self.autostart_var,
                       bg=c["card"], fg=c["fg"], selectcolor=c["panel"], activebackground=c["card"],
                       activeforeground=c["fg"], font=("Segoe UI", 9), command=self._toggle_autostart).pack(anchor="w")

        # ---------- кнопки ----------
        btn_frame = tk.Frame(body, bg=c["bg"])
        btn_frame.pack(fill="x", pady=(12, 30))

        tk.Button(btn_frame, text=t("btn_history", self.lang), bg=c["accent"], fg="#ffffff",
                  activebackground=c["accent_hover"], activeforeground="#ffffff",
                  borderwidth=0, padx=14, pady=7, font=("Segoe UI", 9, "bold"),
                  command=self.history.show).pack(side="left", padx=(0, 8))

        tk.Button(btn_frame, text=t("btn_test", self.lang), bg=c["panel"], fg=c["fg"],
                  activebackground=c["border"], activeforeground="#000000",
                  borderwidth=0, padx=14, pady=7, font=("Segoe UI", 9),
                  command=self._test_toast).pack(side="left", padx=(0, 8))

        tk.Button(btn_frame, text=t("btn_save", self.lang), bg=c["panel"], fg=c["fg"],
                  activebackground=c["border"], activeforeground="#000000",
                  borderwidth=0, padx=14, pady=7, font=("Segoe UI", 9),
                  command=self.save_and_apply).pack(side="left")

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
                tile.configure(highlightbackground=self.colors["accent"], highlightthickness=2)
            else:
                tile.configure(highlightbackground=self.colors["border"], highlightthickness=1)

    # ---------------------------------------------------------------- toast
    def _init_toast(self):
        self.toast = ToastWindow(
            self.root,
            position=self.settings.get("position", "bottom-right"),
            duration=int(self.settings.get("toast_duration", 4)),
            opacity=float(self.settings.get("opacity", 0.95)),
            font_size=int(self.settings.get("font_size", 13)),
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

    # ---------------------------------------------------------------- вікно / трей
    def _show_window(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def _hide_to_tray(self):
        self.root.withdraw()
        if self.tray.available:
            import threading
            threading.Thread(target=self.tray.run, daemon=True).start()

    def _quit_app(self):
        self.monitor.stop()
        self.tray.stop()
        self.root.destroy()

    # ---------------------------------------------------------------- збереження / автозапуск
    def _collect_settings(self):
        self.settings["position"] = self._active_pos
        self.settings["toast_duration"] = int(self.duration_var.get())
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
            self.toast.theme = self.settings.get("theme", "dark")
        try:
            self.dur_val_lbl.config(text=f"{self.duration_var.get()} сек")
            self.op_val_lbl.config(text=f"{self.opacity_var.get():.2f}")
        except Exception:
            pass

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


def main():
    root = tk.Tk()
    start_tray = "--tray" in sys.argv
    app = CopyNotifyApp(root, start_tray=start_tray)
    root.mainloop()


if __name__ == "__main__":
    main()
