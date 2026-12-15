# -*- coding: utf-8 -*-
import tkinter as tk


class ToastWindow:
    """Сповіщення у стилі референсу: заокруглені кути, синя лінія зліва, рамка, хедера."""

    def __init__(self, parent, position="bottom-right", duration=4, opacity=0.95,
                 font_size=13, theme="dark", width=360, max_preview_chars=200,
                 get_text=None):
        self.parent = parent
        self.position = position
        self.duration = duration
        self.opacity = opacity
        self.font_size = font_size
        self.theme = theme
        self.width = width
        self.max_preview_chars = max_preview_chars
        self.get_text = get_text
        self._window = None
        self._timer = None

    # ---------- кольори ----------
    def _colors(self):
        if self.theme == "dark":
            return {
                "bg": "#333333",          # темно-сірий як на референсі
                "border": "#555555",      # рамка
                "accent": "#0078d7",      # синя лінія
                "title": "#ffffff",
                "sub": "#aaaaaa",
                "fg": "#ffffff",
                "close": "#cccccc",
                "close_hover": "#ffffff",
            }
        return {
            "bg": "#f0f0f0",
            "border": "#cccccc",
            "accent": "#0078d7",
            "title": "#333333",
            "sub": "#666666",
            "fg": "#333333",
            "close": "#999999",
            "close_hover": "#333333",
        }

    def show(self, text=None):
        if text is None and self.get_text is not None:
            try:
                text = self.get_text()
            except Exception:
                text = ""
        if not text:
            text = ""

        self._close_existing()

        colors = self._colors()
        preview = text if len(text) <= self.max_preview_chars else text[: self.max_preview_chars] + "…"

        win = tk.Toplevel(self.parent)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        try:
            win.attributes("-alpha", self.opacity)
        except Exception:
            pass
        # Прибираємо вікно з панелі завдань
        try:
            win.attributes("-toolwindow", True)
        except Exception:
            pass
        win.configure(bg=colors["border"])

        # ---------- основна картка з заокругленими кутами ----------
        outer = tk.Frame(win, bg=colors["border"], padx=2, pady=2)
        outer.pack(fill="both", expand=True)

        # Заминуємо заокруглені кути через Canvas
        card_w = self.width
        card_h = 130
        canvas = tk.Canvas(outer, width=card_w, height=card_h, bg=colors["border"],
                           highlightthickness=0)
        canvas.pack()

        r = 16  # радіус заокруглення
        # Тіло картки (заокруглений прямокутник)
        canvas.create_rectangle(r, 0, card_w - r, card_h, fill=colors["bg"], outline="")
        canvas.create_rectangle(0, r, card_w, card_h - r, fill=colors["bg"], outline="")
        canvas.create_arc(0, 0, 2 * r, 2 * r, start=90, extent=90, fill=colors["bg"], outline="")
        canvas.create_arc(card_w - 2 * r, 0, card_w, 2 * r, start=0, extent=90, fill=colors["bg"], outline="")
        canvas.create_arc(0, card_h - 2 * r, 2 * r, card_h, start=180, extent=90, fill=colors["bg"], outline="")
        canvas.create_arc(card_w - 2 * r, card_h - 2 * r, card_w, card_h, start=270, extent=90, fill=colors["bg"], outline="")
        # Рамка навколо (тінь/межа)
        canvas.create_rectangle(r, 0, card_w - r, card_h, outline=colors["border"], width=2)
        canvas.create_rectangle(0, r, card_w, card_h - r, outline=colors["border"], width=2)

        # ---------- синя лінія-градієнт зліва ----------
        # Імітація градієнту кількома смужками
        line_x = 12
        line_w = 4
        shades = ["#005a9e", "#0078d7", "#00aaff", "#0078d7", "#005a9e"]
        for i, shade in enumerate(shades):
            y0 = 20 + i * 18
            y1 = y0 + 18
            if y1 > card_h - 20:
                break
            canvas.create_rectangle(line_x, y0, line_x + line_w, y1, fill=shade, outline="")

        # ---------- текстовий контент ----------
        txt_x = line_x + line_w + 16

        # Заголовок CopyNotify
        canvas.create_text(txt_x, 24, anchor="w", text="CopyNotify",
                           fill=colors["title"], font=("Segoe UI", 12, "bold"))

        # Кнопка X вгорі справа
        close_x = card_w - 22
        close_y = 22
        close_btn = tk.Label(outer, text="✕", bg=colors["bg"], fg=colors["close"],
                             font=("Segoe UI", 11, "bold"), cursor="hand2")
        close_btn.place(x=close_x, y=close_y)

        def on_close(_):
            self.hide()

        close_btn.bind("<Button-1>", on_close)
        close_btn.bind("<Enter>", lambda _: close_btn.config(fg=colors["close_hover"]))
        close_btn.bind("<Leave>", lambda _: close_btn.config(fg=colors["close"]))

        # Малий текст "Скопійовано"
        canvas.create_text(txt_x, 52, anchor="w", text="Скопійовано",
                           fill=colors["sub"], font=("Segoe UI", 9))

        # Лічильник символів (справа в тому ж рядку)
        count_text = f"{len(text)}/{self.max_preview_chars}"
        canvas.create_text(card_w - 22, 52, anchor="e", text=count_text,
                           fill=colors["sub"], font=("Segoe UI", 9))

        # Основний текст (великий)
        # обрізаємо до слів, щоб влезало
        max_chars_line = 45
        lines = []
        words = preview.split()
        cur = ""
        for w in words:
            if len(cur + " " + w) <= max_chars_line:
                cur = (cur + " " + w).strip()
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        body_text = "\n".join(lines[:3])  # максимум 3 рядки
        canvas.create_text(txt_x, 82, anchor="w", text=body_text,
                           fill=colors["fg"], font=("Segoe UI", self.font_size, "bold"))

        # Розміщуємо вікно на екрані
        win.update_idletasks()
        toast_w = win.winfo_width()
        toast_h = win.winfo_height()
        screen_w = win.winfo_screenwidth()
        screen_h = win.winfo_screenheight()

        margin = 24
        pos = self.position
        if pos == "top-left":
            x, y = margin, margin
        elif pos == "top-center":
            x = (screen_w - toast_w) // 2
            y = margin
        elif pos == "top-right":
            x = screen_w - toast_w - margin
            y = margin
        elif pos == "middle-left":
            x = margin
            y = (screen_h - toast_h) // 2
        elif pos == "middle-center":
            x = (screen_w - toast_w) // 2
            y = (screen_h - toast_h) // 2
        elif pos == "middle-right":
            x = screen_w - toast_w - margin
            y = (screen_h - toast_h) // 2
        elif pos == "bottom-left":
            x = margin
            y = screen_h - toast_h - margin
        elif pos == "bottom-center":
            x = (screen_w - toast_w) // 2
            y = screen_h - toast_h - margin
        else:  # bottom-right (стандарт Windows)
            x = screen_w - toast_w - margin
            y = screen_h - toast_h - margin

        win.geometry(f"{toast_w}x{toast_h}+{x}+{y}")
        self._window = win

        self._timer = self.parent.after(self.duration * 1000, self.hide)

    def _close_existing(self):
        if self._window is not None:
            try:
                self._window.destroy()
            except Exception:
                pass
            self._window = None
        if self._timer is not None:
            try:
                self.parent.after_cancel(self._timer)
            except Exception:
                pass
            self._timer = None

    def hide(self):
        self._timer = None
        self._close_existing()
