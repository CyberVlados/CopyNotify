# -*- coding: utf-8 -*-
from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtGui import QClipboard
from PyQt6.QtWidgets import QApplication


class ClipboardMonitor(QObject):
    changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.clipboard = QApplication.clipboard()
        self.clipboard.dataChanged.connect(self._on_changed)
        self._last = ""

    def _on_changed(self):
        text = self.clipboard.text()
        if text and text != self._last:
            self._last = text
            self.changed.emit(text)
