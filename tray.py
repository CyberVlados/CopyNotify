# -*- coding: utf-8 -*-
import sys


class TrayIcon:
    """Іконка в системному лотку (трей) Windows. Доступна лише якщо встановлено pystray."""

    def __init__(self, app, icon_path="assets/icon.ico"):
        self.app = app
        self.icon_path = icon_path
        self._icon = None
        self.available = False
        try:
            import pystray
            from PIL import Image
            self._pystray = pystray
            self._Image = Image
            self.available = True
        except Exception:
            self.available = False

    def run(self):
        if not self.available:
            return
        try:
            image = self._Image.open(self.icon_path)
        except Exception:
            try:
                # fallback: якщо немає файлу іконки, створюємо просту в коді
                image = self._Image.new("RGBA", (64, 64), (0, 120, 215, 255))
            except Exception:
                return

        menu = self._pystray.Menu(
            self._pystray.MenuItem("Відкрити CopyNotify", self._show_window),
            self._pystray.MenuItem("Історія", self._show_history),
            self._pystray.MenuItem("Тест сповіщення", self._test_toast),
            self._pystray.Menu.SEPARATOR,
            self._pystray.MenuItem("Вийти", self._quit),
        )
        self._icon = self._pystray.Icon("CopyNotify", image, "CopyNotify", menu=menu)
        self._icon.run()

    def stop(self):
        if self._icon:
            try:
                self._icon.stop()
            except Exception:
                pass

    # --- дії з меню treю -------------------------------------------------
    def _show_window(self, icon, item):
        self.app.root.after(0, self.app._show_window)

    def _show_history(self, icon, item):
        self.app.root.after(0, self.app.history.show)

    def _test_toast(self, icon, item):
        self.app.root.after(0, self.app._test_toast)

    def _quit(self, icon, item):
        self.app.root.after(0, self.app._quit_app)
        self.stop()
