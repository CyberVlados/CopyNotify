# -*- coding: utf-8 -*-
import sys
import traceback

from PyQt6.QtCore import QObject
from PyQt6.QtWidgets import QApplication, QMessageBox

from settings import load_settings, save_settings
from windows_api import is_autostart_enabled, set_autostart, play_click, is_fullscreen_or_game
from monitor import ClipboardMonitor
from toast import ToastWindow
from tray import TrayIcon
from sound import SoundManager


class AppController(QObject):
    """Керує взаємодією між буфером обміну, тостом і treєм."""

    def __init__(self, app: QApplication):
        super().__init__()
        self.app = app
        self.settings = load_settings()

        self.sound = SoundManager()
        self.sound.set_enabled(self.settings.get("sound", True))
        self.sound.set_type(self.settings.get("sound_type", "click"))
        self.sound.set_volume(self.settings.get("sound_volume", 70))

        self.toast = ToastWindow()
        self.monitor = ClipboardMonitor()
        self.tray = TrayIcon(self.sound)

        # Зв'язки
        self.monitor.changed.connect(self._on_clipboard_changed)
        self.tray.toggle_window.connect(self._toggle_window)
        self.tray.show_history.connect(self._show_history)
        self.tray.test_toast.connect(self._test_toast)
        self.tray.toggle_autostart.connect(self._toggle_autostart)
        self.tray.toggle_sound.connect(self._toggle_sound)
        self.tray.clear_buffer.connect(self._clear_buffer)
        self.tray.quit_app.connect(self._quit_app)
        self.tray.sound_type_changed.connect(self._on_sound_type_changed)
        self.tray.sound_volume_changed.connect(self._on_sound_volume_changed)

        # Трей відразу у лотку
        self.tray.show()

        print("CopyNotify запущено. Моніторинг буфера активний.")

    def _on_clipboard_changed(self, text: str):
        if not text:
            print("Clipboard порожній, ігноруємо")
            return

        print(f"Скопійовано: {text[:50]}...")

        # Звук
        self.sound.play()

        # Не показуємо якщо повноекранна гра / додаток
        if is_fullscreen_or_game():
            print("Повноекранний режим, не показуємо toast")
            return

        # Показуємо toast завжди
        self.toast.show_content(text)

    def _toggle_window(self):
        self._test_toast()

    def _show_history(self):
        pass

    def _test_toast(self):
        self.toast.show_content("Тестове сповіщення CopyNotify")

    def _toggle_autostart(self, checked: bool):
        self.settings["autostart"] = checked
        save_settings(self.settings)

    def _toggle_sound(self, checked: bool):
        self.settings["sound"] = checked
        self.sound.set_enabled(checked)
        save_settings(self.settings)

    def _on_sound_type_changed(self, sound_type: str):
        self.settings["sound_type"] = sound_type
        self.sound.set_type(sound_type)
        save_settings(self.settings)

    def _on_sound_volume_changed(self, volume: int):
        self.settings["sound_volume"] = volume
        self.sound.set_volume(volume)
        save_settings(self.settings)

    def _clear_buffer(self):
        clip = QApplication.clipboard()
        clip.clear()

    def _quit_app(self):
        self.app.quit()


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    try:
        controller = AppController(app)
    except Exception as e:
        traceback.print_exc()
        QMessageBox.critical(None, "CopyNotify", f"Помилка запуску:\n{e}")
        return 1

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
