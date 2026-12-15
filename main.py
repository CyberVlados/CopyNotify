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
        "bg": "#18181b",
        "panel": "#27272a",
        "fg": "#fafafa",
        "muted": "#a1a1aa",
        "accent": "#3b82f6",
        "accent_hover": "#2563eb",
        "border": "#3f3f46",
        "entry": "#27272a",
        "tile_bg": "#3f3f46",
        "tile_active": "#3b82f6",
        "tile_text": "#ffffff",
        "card": "#27272a",
    },
    "light": {
        "bg": "#fafafa",
        "panel": "#ffffff",
        "fg": "#18181b",
        "muted": "#71717a",
        "accent": "#3b82f6",
        "accent_hover": "#2563eb",
        "border": "#e4e4e7",
        "entry": "#ffffff",
        "tile_bg": "#e4e4e7",
        "tile_active": "#3b82f6",
        "tile_text": "#ffffff",
        "card": "#ffffff",
    },
}


class CopyNotifyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CopyNotify")
        self.root.geometry("560x860")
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

        # --- інтерфейс (прокручуваний) ---
        self._build_scrollable_ui()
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
        for widget in self.root.winfo_children():
            widget.destroy()
        self.colors = self._theme_colors()
        self.root.configure(bg=self.colors["bg"])
        self._build_scrollable_ui()

    # ---------------------------------------------------------------- прокручуваний UI
    def _build_scrollable_ui(self):
        c = self.colors

        # зовнішній canvas для прокрутки
        self.canvas = tk.Canvas(self.root, bg=c["bg"], highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.root, command=self.canvas.yview, width=12)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # фрейм всередині canvas
        self.body = tk.Frame(self.canvas, bg=c["bg"])
        self.body_id = self.canvas.create_window((0, 0), window=self.body, anchor="nw", width=540)

        def on_configure(_):
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))

        def on_canvas_resize(event):
            self.canvas.itemconfig(self.body_id, width=event.width)

        self.body.bind("<Configure>", on_configure)
        self.canvas.bind("<Configure>", on_canvas_resize)

        # міше коліще для прокрутки
        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)

        self._build_ui_content()

    def _build_ui_content(self):
        c = self.colors
        body = self.body

        # ---------- заголовок ----------
        header = tk.Frame(body, bg=c["panel"], height=80)
        header.pack(fill="x", pady=(0, 20))
        header.pack_propagate(False)

        # іконка в заголовку (спробуємо завантажити)
        try:
            self._icon_img = tk.PhotoImage(file="assets/icon_64.png")
            icon_lbl = tk.Label(header, image=self._icon_img, bg=c["panel"])
            icon_lbl.image = self._icon_img
            icon_lbl.pack(side="left", padx=(18, 12), pady=12)
        except Exception:
            pass

        title = tk.Label(header, text="CopyNotify", bg=c["panel"], fg=c["fg"],
                         font=("Segoe UI", 18, "bold"))
        title.pack(side="left", pady=(16, 2), anchor="w")

        subtitle = tk.Label(header, text=t("app_subtitle", self.lang), bg=c["panel"], fg=c["muted"],
                            font=("Segoe UI", 9))
        subtitle.pack(side="left", pady=(42, 0))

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
                tile = tk.Frame(row_fr, bg=c["tile_bg"], width=110, height=78, highlightbackground=c["border"],
                                highlightthickness=1, cursor="hand2")
                tile.pack(side="left", padx=5)
                tile.pack_propagate(False)

                inner = tk.Frame(tile, bg=c["tile_bg"])
                inner.place(relx=0.5, rely=0.5, anchor="center")

                lbl_icon = tk.Label(inner, text=icon, bg=c["tile_bg"], fg=c["tile_text"],
                                    font=("Segoe UI", 18))
                lbl_icon.pack()

                lbl_txt = tk.Label(inner, text=t(label_key, self.lang), bg=c["tile_bg"], fg=c["tile_text"],
                                   font=("Segoe UI", 8, "bold"), wraplength=92, justify="center")
                lbl_txt.pack()

                def make_handler(k=key, tw=tile):
                    return lambda _: self._select_position(k, tw)

                for w in (tile, inner, lbl_icon, lbl_txt):
                    w.bind("<Button-1>", make_handler())

                self.pos_tiles[key] = tile
        self._refresh_pos_tiles()

        # ---------- тривалість ----------
        self._slider_section(body, t("duration_label", self.lang), self.settings.get("toast_duration", 4),
                             1, 30, " сек", "duration_var", IntVar=tk.IntVar)

        # ---------- ширина ----------
        self._slider_section(body, t("width_label", self.lang), self.settings.get("toast_width", 360),
                             250, 550, " пкс", "width_var", IntVar=tk.IntVar)

        # ---------- розмір шрифту ----------
        self._slider_section(body, t("font_size_label", self.lang), self.settings.get("font_size", 11),
                             8, 24, " пт", "font_var", IntVar=tk.IntVar)

        # ---------- прозорість ----------
        self._slider_section(body, t("opacity_label", self.lang), self.settings.get("opacity", 0.95),
                             0.4, 1.0, "", "opacity_var", DoubleVar=tk.DoubleVar, res=0.05)

        # ---------- тема ----------
        theme_card = tk.Frame(body, bg=c["card"], padx=18, pady=14, highlightbackground=c["border"],
                              highlightthickness=1)
        theme_card.pack(fill="x", pady=(0, 16))

        tk.Label(theme_card, text=t("theme_label", self.lang), bg=c["card"], fg=c["fg"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 8))

        self.theme_var = tk.StringVar(value=self.settings.get("theme", "dark"))
        theme_row = tk.Frame(theme_card, bg=c["card"])
        theme_row.pack(anchor="w")
        tk.Radiobutton(theme_row, text="Темна", variable=self.theme_var, value="dark",
                       bg=c["card"], fg=c["fg"], selectcolor=c["panel"], activebackground=c["card"],
                       activeforeground=c["fg"], font=("Segoe UI", 9), command=self._switch_theme).pack(side="left", padx=(0, 20))
        tk.Radiobutton(theme_row, text="Світла", variable=self.theme_var, value="light",
                       bg=c["card"], fg=c["fg"], selectcolor=c["panel"], activebackground=c["card"],
                       activeforeground=c["fg"], font=("Segoe UI", 9), command=self._switch_theme).pack(side="left")

        # ---------- мова ----------
        lang_card = tk.Frame(body, bg=c["card"], padx=18, pady=14, highlightbackground=c["border"],
                             highlightthickness=1)
        lang_card.pack(fill="x", pady=(0, 16))

        tk.Label(lang_card, text=t("language_label", self.lang), bg=c["card"], fg=c["fg"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 8))

        self.lang_var = tk.StringVar(value=self.lang)
        lang_row = tk.Frame(lang_card, bg=c["card"])
        lang_row.pack(anchor="w")
        for code, name in LANGUAGES.items():
            tk.Radiobutton(lang_row, text=name, variable=self.lang_var, value=code,
                           bg=c["card"], fg=c["fg"], selectcolor=c["panel"], activebackground=c["card"],
                           activeforeground=c["fg"], font=("Segoe UI", 9),
                           command=self._switch_language).pack(side="left", padx=(0, 20))

        # ---------- автозапуск ----------
        ast_card = tk.Frame(body, bg=c["card"], padx=18, pady=14, highlightbackground=c["border"],
                            highlightthickness=1)
        ast_card.pack(fill="x", pady=(0, 16))

        self.autostart_var = tk.BooleanVar(value=is_autostart_enabled())
        tk.Checkbutton(ast_card, text=t("autostart_label", self.lang), variable=self.autostart_var,
                       bg=c["card"], fg=c["fg"], selectcolor=c["panel"], activebackground=c["card"],
                       activeforeground=c["fg"], font=("Segoe UI", 9), command=self._toggle_autostart).pack(anchor="w")

        # ---------- кнопки ----------
        btn_frame = tk.Frame(body, bg=c["bg"])
        btn_frame.pack(fill="x", pady=(12, 24))

        tk.Button(btn_frame, text=t("btn_history", self.lang), bg=c["accent"], fg="#ffffff",
                  activebackground=c["accent_hover"], activeforeground="#ffffff",
                  borderwidth=0, padx=16, pady=8, font=("Segoe UI", 9, "bold"),
                  command=self.history.show).pack(side="left", padx=(0, 10))

        tk.Button(btn_frame, text=t("btn_save", self.lang), bg=c["panel"], fg=c["fg"],
                  activebackground=c["border"], activeforeground="#000000",
                  borderwidth=0, padx=16, pady=8, font=("Segoe UI", 9),
                  command=self.save_and_apply).pack(side="left", padx=(0, 10))

        tk.Button(btn_frame, text=t("btn_test", self.lang), bg=c["panel"], fg=c["fg"],
                  activebackground=c["border"], activeforeground="#000000",
                  borderwidth=0, padx=16, pady=8, font=("Segoe UI", 9),
                  command=self._test_toast).pack(side="left")

    def _slider_section(self, parent, label, value, frm, to, suffix, attr, IntVar=None, DoubleVar=None, res=None):
        c = self.colors
        card = tk.Frame(parent, bg=c["card"], padx=18, pady=14, highlightbackground=c["border"],
                        highlightthickness=1)
        card.pack(fill="x", pady=(0, 16))

        row = tk.Frame(card, bg=c["card"])
        row.pack(fill="x", pady=(0, 4))

        tk.Label(row, text=label, bg=c["card"], fg=c["fg"], font=("Segoe UI", 12, "bold")).pack(side="left")
        self._slider_value_lbl = tk.Label(row, text=f"{value}{suffix}", bg=c["card"], fg=c["muted"],
                                          font=("Segoe UI", 9))
        self._slider_value_lbl.pack(side="right")

        if DoubleVar is not None:
            var = tk.DoubleVar(value=float(value))
        else:
            var = tk.IntVar(value=int(value))
        setattr(self, attr, var)

        scale = tk.Scale(card, from_=frm, to=to, resolution=res if res else 1, orient="horizontal",
                         variable=var, command=lambda v: self._on_slider_change(attr, suffix),
                         bg=c["card"], fg=c["fg"], troughcolor=c["panel"], highlightthickness=0,
                         length=480, font=("Segoe UI", 9), showvalue=0)
        scale.pack(fill="x")

    def _on_slider_change(self, attr, suffix):
        var = getattr(self, attr)
        val = var.get()
        if isinstance(val, float):
            text = f"{val:.2f}{suffix}"
        else:
            text = f"{int(val)}{suffix}"
        # оновлюємо лейбл значення (може бути кілька, оновлюємо останній)
        self._slider_value_lbl.config(text=text)
        self._save_live()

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
