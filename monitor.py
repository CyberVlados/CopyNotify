# -*- coding: utf-8 -*-
import ctypes
from ctypes import wintypes
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from PyQt6.QtGui import QClipboard
from PyQt6.QtWidgets import QApplication

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

# --- Windows clipboard listener ---
WM_CLIPBOARDUPDATE = 0x031D
HWND_MESSAGE = -3


class ClipboardMonitor(QObject):
    changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.clipboard = QApplication.clipboard()
        self._last = ""
        self._hwnd = None
        self._native_listener = False

        # Таймер для надійного перевірки буфера (fallback + основний на Windows)
        self._poll_timer = QTimer()
        self._poll_timer.setInterval(150)  # перевіряємо кожні 150 мс
        self._poll_timer.timeout.connect(self._poll_clipboard)
        self._poll_timer.start()

        # Спробуємо зареєструвати нативний Windows clipboard listener
        self._try_native_listener()

    # --- Нативний Windows listener ---------------------------------------
    def _try_native_listener(self):
        try:
            # Створимо приховане вікно для отримання повідомлень WM_CLIPBOARDUPDATE
            self._hwnd = user32.CreateWindowExW(
                0, "STATIC", None, 0, 0, 0, 0, 0,
                HWND_MESSAGE, None, kernel32.GetModuleHandleW(None), None
            )
            if self._hwnd:
                ok = user32.AddClipboardFormatListener(self._hwnd)
                if ok:
                    self._native_listener = True
                    # Підписуємося на повідомлення через Qt
                    self.app = QApplication.instance()
                    if self.app:
                        self.app.installNativeEventFilter(self)
        except Exception as e:
            print("Нативний clipboard listener не зареєстровано:", e)
            self._native_listener = False

    def nativeEventFilter(self, eventType, message):
        if self._native_listener and self._hwnd is not None:
            msg = ctypes.wintypes.MSG.from_address(message.__int__())
            if msg.message == WM_CLIPBOARDUPDATE and msg.hwnd == self._hwnd:
                self._check_clipboard()
        return False, 0

    # --- Перевірка буфера ------------------------------------------------
    def _check_clipboard(self):
        try:
            text = self.clipboard.text()
        except Exception:
            return
        if text and text != self._last:
            self._last = text
            self.changed.emit(text)

    def _poll_clipboard(self):
        self._check_clipboard()

    def _on_changed(self):
        text = self.clipboard.text()
        if text and text != self._last:
            self._last = text
            self.changed.emit(text)

    def stop(self):
        try:
            self._poll_timer.stop()
        except Exception:
            pass
        if self._native_listener and self._hwnd is not None:
            try:
                user32.RemoveClipboardFormatListener(self._hwnd)
            except Exception:
                pass
            try:
                user32.DestroyWindow(self._hwnd)
            except Exception:
                pass
