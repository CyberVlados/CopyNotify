# -*- coding: utf-8 -*-
import sys
import pystray
from PIL import Image


class TrayIcon:
    """Іконка в системному лотку (трей) Windows."""

    def __init__(self, app, icon_path="assets/icon.ico"):
        self.app = app
        self.icon_path = icon_path
        self._icon = None

    def run(self):
        image = Image.open(self.icon_path)
        menu = pystray.Menu(
            pystray.MenuItem("Відкрити CopyNotify", self._show_window),
            pystray.MenuItem("Історія", self._show_history),
            pystray.MenuItem("Тест сповіщення", self._test_toast),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Вийти", self._quit),
        )
        self._icon = pystray.Icon("CopyNotify", image, "CopyNotify", menu=menu)
        self._icon.run()

    def stop(self):
        if self._icon:
            try:
                self._icon.stop()
            except Exception:
                pass

    # --- дії з меню трею -------------------------------------------------
    def _show_window(self, icon, item):
        self.app.root.after(0, self.app._show_window)

    def _show_history(self, icon, item):
        self.app.root.after(0, self.app.history.show)

    def _test_toast(self, icon, item):
        self.app.root.after(0, self.app._test_toast)

    def _quit(self, icon, item):
        self.app.root.after(0, self.app._quit_app)
        self.stop()
