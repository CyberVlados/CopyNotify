import tkinter as tk
from tkinter import ttk, messagebox

from settings import load_settings, save_settings, set_autostart, is_autostart_enabled, APP_NAME
from clipboard_monitor import ClipboardMonitor
from toast_window import ToastWindow
from history import HistoryWindow


class CopyNotifyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CopyNotify")
        self.root.geometry("420x560")
        self.root.resizable(False, False)

        self.settings = load_settings()

        self.colors = self._theme_colors()
        self.root.configure(bg=self.colors["bg"])

        self.style = ttk.Style()
        try:
            self.style.theme_use("clam")
        except Exception:
            pass

        self._apply_ttk_styles()

        # компоненти
        self.toast = None
        self.history = HistoryWindow(root, self.settings, on_copy=self._copy_to_clipboard)
        self.monitor = ClipboardMonitor(callback=self._on_clipboard_changed,
                                        ignore_images=self.settings.get("ignore_images", False))

        self._build_ui()
        self._init_toast()
        self.monitor.start()

        # закриття — ховаємо в трей/в консоль (просто ховаємо вікно, монітор працює далі)
        self.root.protocol("WM_DELETE_WINDOW", self._hide_window)

    # ---------- тема ----------
    def _theme_colors(self):
        theme = self.settings.get("theme", "dark")
        if theme == "dark":
            return {
                "bg": "#2d2d2d",
                "fg": "#ffffff",
                "panel": "#3d3d3d",
                "entry": "#3d3d3d",
                "accent": "#0078d7",
                "accent_hover": "#005a9e",
                "border": "#444444",
                "text_muted": "#b0b0b0",
            }
        return {
            "bg": "#f5f5f5",
            "fg": "#000000",
            "panel": "#eaeaea",
            "entry": "#ffffff",
            "accent": "#0078d7",
            "accent_hover": "#005a9e",
            "border": "#cccccc",
            "text_muted": "#555555",
        }

    def _apply_ttk_styles(self):
        c = self.colors
        self.style.configure("TFrame", background=c["bg"])
        self.style.configure("TLabel", background=c["bg"], foreground=c["fg"], font=("Segoe UI", 10))
        self.style.configure("Header.TLabel", background=c["bg"], foreground=c["fg"],
                             font=("Segoe UI", 13, "bold"))
        self.style.configure("TCheckbutton", background=c["bg"], foreground=c["fg"],
                             font=("Segoe UI", 9))
        self.style.map("TCheckbutton", background=[("active", c["bg"])])
        self.style.configure("TRadiobutton", background=c["bg"], foreground=c["fg"],
                             font=("Segoe UI", 9))
        self.style.configure("TCombobox", fieldbackground=c["entry"], background=c["panel"])

    # ---------- побудова інтерфейсу ----------
    def _build_ui(self):
        c = self.colors

        header = tk.Frame(self.root, bg=c["panel"], height=60)
        header.pack(fill="x")
        header.pack_propagate(False)

        title = tk.Label(header, text="CopyNotify", bg=c["panel"], fg=c["fg"],
                         font=("Segoe UI", 16, "bold"))
        title.pack(side="left", padx=16, pady=14)

        subtitle = tk.Label(header, text="повідомлення про буфер обміну", bg=c["panel"],
                            fg=c["text_muted"], font=("Segoe UI", 8))
        subtitle.pack(side="left", padx=(0, 16), pady=(30, 0))

        body = tk.Frame(self.root, bg=c["bg"], padx=20, pady=16)
        body.pack(fill="both", expand=True)

        # статус
        self.status_var = tk.StringVar(value="Моніторинг…")
        self.status_lbl = tk.Label(body, textvariable=self.status_var, bg=c["bg"], fg=c["text_muted"],
                                   font=("Segoe UI", 9))
        self.status_lbl.pack(anchor="w", pady=(0, 14))

        # розділ: позиція тостів
        tk.Label(body, text="Де показувати сповіщення", bg=c["bg"], fg=c["fg"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")

        self.pos_var = tk.StringVar(value=self.settings.get("position", "bottom-right"))
        positions = [("Ніж правий кут", "bottom-right"),
                     ("Ніж лівий кут", "bottom-left"),
                     ("Вгору правий кут", "top-right"),
                     ("Вгору лівий кут", "top-left")]
        pos_frame = tk.Frame(body, bg=c["bg"])
        pos_frame.pack(anchor="w", pady=(4, 14))
        for i, (label, val) in enumerate(positions):
            rb = tk.Radiobutton(pos_frame, text=label, variable=self.pos_var, value=val,
                                bg=c["bg"], fg=c["fg"], selectcolor=c["panel"],
                                activebackground=c["bg"], activeforeground=c["fg"],
                                font=("Segoe UI", 9), command=self._save_live)
            rb.grid(row=i // 2, column=i % 2, sticky="w", padx=(0, 20), pady=2)

        # тривалість
        tk.Label(body, text="Чиміи тривати сповіщення (секунд)", bg=c["bg"], fg=c["fg"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.duration_var = tk.IntVar(value=int(self.settings.get("toast_duration", 4)))
        dur_frame = tk.Frame(body, bg=c["bg"])
        dur_frame.pack(anchor="w", pady=(4, 14))
        tk.Spinbox(dur_frame, from_=1, to=60, textvariable=self.duration_var, width=5,
                   command=self._save_live, font=("Segoe UI", 10), bg=c["entry"], fg=c["fg"],
                   buttonbackground=c["panel"]).pack(side="left")
        tk.Label(dur_frame, text=" сек", bg=c["bg"], fg=c["text_muted"], font=("Segoe UI", 9)).pack(side="left", padx=(6, 0))

        # розмір шрифту
        tk.Label(body, text="Розмір шрифту", bg=c["bg"], fg=c["fg"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.font_var = tk.IntVar(value=int(self.settings.get("font_size", 10)))
        font_frame = tk.Frame(body, bg=c["bg"])
        font_frame.pack(anchor="w", pady=(4, 14))
        tk.Spinbox(font_frame, from_=8, to=24, textvariable=self.font_var, width=5,
                   command=self._save_live, font=("Segoe UI", 10), bg=c["entry"], fg=c["fg"],
                   buttonbackground=c["panel"]).pack(side="left")
        tk.Label(font_frame, text=" пт", bg=c["bg"], fg=c["text_muted"], font=("Segoe UI", 9)).pack(side="left", padx=(6, 0))

        # прозорість
        tk.Label(body, text="Прозорість сповіщень", bg=c["bg"], fg=c["fg"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.opacity_var = tk.DoubleVar(value=float(self.settings.get("opacity", 0.95)))
        op_frame = tk.Frame(body, bg=c["bg"])
        op_frame.pack(anchor="w", pady=(4, 14))
        tk.Scale(op_frame, from_=0.4, to=1.0, resolution=0.05, orient="horizontal",
                 variable=self.opacity_var, command=lambda _: self._save_live(),
                 bg=c["bg"], fg=c["fg"], troughcolor=c["panel"], highlightthickness=0,
                 length=200).pack(side="left")
        tk.Label(op_frame, text=" ", bg=c["bg"]).pack(side="left")

        # тема
        tk.Label(body, text="Тема оформлення", bg=c["bg"], fg=c["fg"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.theme_var = tk.StringVar(value=self.settings.get("theme", "dark"))
        theme_frame = tk.Frame(body, bg=c["bg"])
        theme_frame.pack(anchor="w", pady=(4, 14))
        tk.Radiobutton(theme_frame, text="Темна", variable=self.theme_var, value="dark",
                       bg=c["bg"], fg=c["fg"], selectcolor=c["panel"],
                       activebackground=c["bg"], activeforeground=c["fg"],
                       font=("Segoe UI", 9), command=self._apply_theme).pack(side="left", padx=(0, 16))
        tk.Radiobutton(theme_frame, text="Світла", variable=self.theme_var, value="light",
                       bg=c["bg"], fg=c["fg"], selectcolor=c["panel"],
                       activebackground=c["bg"], activeforeground=c["fg"],
                       font=("Segoe UI", 9), command=self._apply_theme).pack(side="left")

        # автозапуск
        self.autostart_var = tk.BooleanVar(value=is_autostart_enabled())
        ast_frame = tk.Frame(body, bg=c["bg"])
        ast_frame.pack(anchor="w", pady=(18, 4))
        tk.Checkbutton(ast_frame, text="Автозапуск разом із Windows", variable=self.autostart_var,
                       bg=c["bg"], fg=c["fg"], selectcolor=c["panel"],
                       activebackground=c["bg"], activeforeground=c["fg"],
                       font=("Segoe UI", 9), command=self._toggle_autostart).pack(side="left")

        # кніпки нижче
        btn_frame = tk.Frame(body, bg=c["bg"])
        btn_frame.pack(fill="x", pady=(18, 0))

        tk.Button(btn_frame, text="Історія копійованих", bg=c["accent"], fg="#ffffff",
                  activebackground=c["accent_hover"], activeforeground="#ffffff",
                  borderwidth=0, padx=14, pady=7, font=("Segoe UI", 9, "bold"),
                  command=self.history.show).pack(side="left", padx=(0, 8))

        tk.Button(btn_frame, text="Зберегти", bg=c["panel"], fg=c["fg"],
                  activebackground=c["border"], activeforeground="#000000",
                  borderwidth=0, padx=14, pady=7, font=("Segoe UI", 9),
                  command=self.save_and_apply).pack(side="left", padx=(0, 8))

        tk.Button(btn_frame, text="Перевірити зараз", bg=c["panel"], fg=c["fg"],
                  activebackground=c["border"], activeforeground="#000000",
                  borderwidth=0, padx=14, pady=7, font=("Segoe UI", 9),
                  command=self._test_toast).pack(side="left")

    # ---------- логіка ----------
    def _init_toast(self):
        self.toast = ToastWindow(
            self.root,
            position=self.settings.get("position", "bottom-right"),
            duration=int(self.settings.get("toast_duration", 4)),
            opacity=float(self.settings.get("opacity", 0.95)),
            font_size=int(self.settings.get("font_size", 10)),
            theme=self.settings.get("theme", "dark"),
            max_preview_chars=int(self.settings.get("max_preview_chars", 200)),
        )

    def _on_clipboard_changed(self, text):
        """Викликається з поточного потоку монітора."""
        # оновлюємо історію в головному потоці
        self.root.after(0, lambda: self.history.add(text))
        # показуємо toast
        self.root.after(0, lambda: self.toast.show(text))
        self.root.after(0, lambda: self.status_var.set(f"Останнє: {text[:40]}…" if len(text) > 40 else f"Останнє: {text}"))

    def _copy_to_clipboard(self, text):
        try:
            import pyperclip
            pyperclip.copy(text)
            self.status_var.set("Скопійовано з історії")
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося скопіювати: {e}")

    def _apply_theme(self):
        self.colors = self._theme_colors()
        self.root.configure(bg=self.colors["bg"])
        self._apply_ttk_styles()
        # перемалюємо простіше — перезапускаємо вікно налаштувань приза ціль просто оновлюємо кольори toast
        self.save_and_apply()

    def _save_live(self):
        self._collect_settings()
        save_settings(self.settings)
        if self.toast:
            self.toast.position = self.settings.get("position", "bottom-right")
            self.toast.duration = int(self.settings.get("toast_duration", 4))
            self.toast.opacity = float(self.settings.get("opacity", 0.95))
            self.toast.font_size = int(self.settings.get("font_size", 10))
            self.toast.theme = self.settings.get("theme", "dark")

    def save_and_apply(self):
        self._collect_settings()
        save_settings(self.settings)
        self._init_toast()
        self.status_var.set("Налаштування збережено")
        self.root.after(1500, lambda: self.status_var.set("Моніторинг…"))

    def _collect_settings(self):
        self.settings["position"] = self.pos_var.get()
        self.settings["toast_duration"] = int(self.duration_var.get())
        self.settings["font_size"] = int(self.font_var.get())
        self.settings["opacity"] = round(float(self.opacity_var.get()), 2)
        self.settings["theme"] = self.theme_var.get()

    def _toggle_autostart(self):
        ok = set_autostart(bool(self.autostart_var.get()))
        if ok:
            self.settings["autostart"] = bool(self.autostart_var.get())
            save_settings(self.settings)
        else:
            messagebox.showerror("Помилка", "Не вдалося змінити автозапуск. Запустіть програму від імені адміністратора.")
            self.autostart_var.set(not self.autostart_var.get())

    def _test_toast(self):
        self.toast.show("Тестове сповіщення CopyNotify працює!")

    def _hide_window(self):
        # при закритті ховаємо вікно, але програма працює далі (автозапуск)
        self.root.withdraw()


def main():
    root = tk.Tk()
    app = CopyNotifyApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
