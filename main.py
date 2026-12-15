# -*- coding: utf-8 -*-
import sys

from PyQt6.QtCore import QObject, QTimer
from PyQt6.QtGui import QClipboard
from PyQt6.QtWidgets import QApplication

from settings import load_settings, save_settings
from windows_api import is_autostart_enabled, set_autostart, play_click, is_fullscreen_or_game
from monitor import ClipboardMonitor
from toast import ToastWindow
from tray import TrayIcon


class AppController(QObject):
    """Керує взаємодією між буфером обміну, тостом і треєм."""

    def __init__(self, app: QApplication):
        super().__init__()
        self.app = app
        self.settings = load_settings()

        self.toast = ToastWindow()
        self.monitor = ClipboardMonitor()
        self.tray = TrayIcon()

        # Зв'язки
        self.monitor.changed.connect(self._on_clipboard_changed)
        self.tray.toggle_window.connect(self._toggle_window)
        self.tray.show_history.connect(self._show_history)
        self.tray.test_toast.connect(self._test_toast)
        self.tray.toggle_autostart.connect(self._toggle_autostart)
        self.tray.toggle_sound.connect(self._toggle_sound)
        self.tray.clear_buffer.connect(self._clear_buffer)
        self.tray.quit_app.connect(self._quit_app)

        # Трей відразу у лотку
        self.tray.show()

        # Якщо увімкнено автозапуск — запускаємо тихо (вікно не вилазить)
        if self.settings.get("autostart", False):
            pass  # вікно і так не створюється, трей працює

    def _on_clipboard_changed(self, text: str):
        if not self.settings.get("sound", True):
            pass
        else:
            play_click()

        # Не показуємо якщо повноекранна гра / додаток
        if is_fullscreen_or_game():
            return

        if self.toast.isVisible():
            # Оновлюємо на місці + імпульс масштабу
            self.toast.show_content(text)
        else:
            self.toast.show_content(text)

    def _toggle_window(self):
        # У цьому дизайні головного вікна немає — трей керує тостом
        self._test_toast()

    def _show_history(self):
        # Історія не реалізована у цій версії (тільки поточний тост)
        pass

    def _test_toast(self):
        self.toast.show_content("Тестове сповіщення CopyNotify")

    def _toggle_autostart(self, checked: bool):
        self.settings["autostart"] = checked
        save_settings(self.settings)

    def _toggle_sound(self, checked: bool):
        self.settings["sound"] = checked
        save_settings(self.settings)

    def _clear_buffer(self):
        clip = QApplication.clipboard()
        clip.clear()

    def _quit_app(self):
        self.app.quit()


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    controller = AppController(app)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
