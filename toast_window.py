import tkinter as tk


class ToastWindow:
    """Сучасне toast-сповіщення, яке з'являється на екрані."""

    def __init__(self, parent, position="bottom-right", duration=4, opacity=0.95,
                 font_size=11, theme="dark", width=360, max_preview_chars=200,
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

    def _colors(self):
        if self.theme == "dark":
            return {
                "bg": "#2d2d2d",
                "fg": "#ffffff",
                "accent": "#0078d7",
                "border": "#3d3d3d",
                "muted": "#a0a0a0",
            }
        return {
            "bg": "#fafafa",
            "fg": "#202020",
            "accent": "#0078d7",
            "border": "#e5e5e5",
            "muted": "#666666",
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
        win.configure(bg=colors["border"])

        # Внішня рамка (акцентна ліва смужка + невидима рамка для вигляду)
        outer = tk.Frame(win, bg=colors["border"], padx=2, pady=2)
        outer.pack(fill="both", expand=True)

        card = tk.Frame(outer, bg=colors["bg"], padx=14, pady=12)
        card.pack(fill="both", expand=True)

        # Ліва акцентна смужка
        accent_bar = tk.Frame(card, bg=colors["accent"], width=4)
        accent_bar.pack(side="left", fill="y", padx=(0, 12))

        # Текст
        label = tk.Label(card, text=preview, bg=colors["bg"], fg=colors["fg"],
                         font=("Segoe UI", self.font_size), wraplength=self.width - 60,
                         justify="left", anchor="w")
        label.pack(side="left", fill="both", expand=True)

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
        else:  # bottom-right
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
