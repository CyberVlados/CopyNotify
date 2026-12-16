# -*- coding: utf-8 -*-
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from PyQt6.QtGui import QClipboard
from PyQt6.QtWidgets import QApplication


class ClipboardMonitor(QObject):
    changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.clipboard = QApplication.clipboard()
        self.clipboard.dataChanged.connect(self._on_changed)
        self._last = ""

        # Таймер для надійного перевірки буфера (щоб не пропустити жодне копіювання)
        self._poll_timer = QTimer()
        self._poll_timer.setInterval(300)  # перевіряємо кожні 300 мс
        self._poll_timer.timeout.connect(self._poll_clipboard)
        self._poll_timer.start()

    def _on_changed(self):
        text = self.clipboard.text()
        if text and text != self._last:
            self._last = text
            self.changed.emit(text)

    def _poll_clipboard(self):
        try:
            text = self.clipboard.text()
        except Exception:
            return
        if text and text != self._last:
            self._last = text
            self.changed.emit(text)

    def stop(self):
        try:
            self._poll_timer.stop()
        except Exception:
            pass
