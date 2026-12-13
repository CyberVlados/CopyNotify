import tkinter as tk


class ToastWindow:
    """Маленьке сповіщення, що з'являється зі боку екрана."""

    def __init__(self, parent, position="bottom-right", duration=4, opacity=0.95,
                 font_size=10, theme="dark", max_preview_chars=200):
        self.parent = parent
        self.position = position
        self.duration = duration
        self.opacity = opacity
        self.font_size = font_size
        self.theme = theme
        self.max_preview_chars = max_preview_chars
        self._window = None
        self._timer = None

    # кольори залежно від теми
    def _colors(self):
        if self.theme == "dark":
            return {
                "bg": "#2d2d2d",
                "fg": "#ffffff",
                "accent": "#0078d7",
                "border": "#444444",
            }
        return {
            "bg": "#f5f5f5",
            "fg": "#000000",
            "accent": "#0078d7",
            "border": "#cccccc",
        }

    def show(self, text):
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

        colors = self._colors()
        preview = text if len(text) <= self.max_preview_chars else text[: self.max_preview_chars] + "..."

        win = tk.Toplevel(self.parent)
        win.overrideredirect(True)  # без рамок вікна
        win.attributes("-topmost", True)
        try:
            win.attributes("-alpha", self.opacity)
        except Exception:
            pass
        win.configure(bg=colors["border"])

        frame = tk.Frame(win, bg=colors["bg"], padx=12, pady=10, highlightbackground=colors["accent"],
                         highlightthickness=2)
        frame.pack(fill="both", expand=True, padx=2, pady=2)

        label = tk.Label(frame, text=preview, bg=colors["bg"], fg=colors["fg"],
                         font=("Segoe UI", self.font_size), wraplength=340, justify="left")
        label.pack(anchor="w")

        # розрахунок розміру та позиції
        win.update_idletasks()
        width = win.winfo_width()
        height = win.winfo_height()
        screen_w = win.winfo_screenwidth()
        screen_h = win.winfo_screenheight()

        margin = 20
        if self.position == "bottom-right":
            x = screen_w - width - margin
            y = screen_h - height - margin
        elif self.position == "bottom-left":
            x = margin
            y = screen_h - height - margin
        elif self.position == "top-right":
            x = screen_w - width - margin
            y = margin
        else:  # top-left
            x = margin
            y = margin

        win.geometry(f"{width}x{height}+{x}+{y}")

        self._window = win

        # automatichne znykannya
        self._timer = self.parent.after(self.duration * 1000, self.hide)

    def hide(self):
        self._timer = None
        if self._window is not None:
            try:
                self._window.destroy()
            except Exception:
                pass
            self._window = None
