# -*- coding: utf-8 -*-
from PyQt6.QtCore import QObject, pyqtSignal, Qt
from PyQt6.QtGui import QAction, QIcon, QPixmap, QPainter, QColor
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu

from windows_api import is_autostart_enabled, set_autostart
from settings import load_settings, save_settings


SOUND_TYPES = [
    ("none", "Без звуку"),
    ("click", "Мікроклацання"),
    ("pop", "М'яке плискання"),
    ("ding", "Дзин"),
    ("wood", "Деревина"),
]


class TrayIcon(QSystemTrayIcon):
    toggle_window = pyqtSignal()
    show_history = pyqtSignal()
    test_toast = pyqtSignal()
    toggle_autostart = pyqtSignal(bool)
    toggle_sound = pyqtSignal(bool)
    sound_type_changed = pyqtSignal(str)
    sound_volume_changed = pyqtSignal(int)
    clear_buffer = pyqtSignal()
    quit_app = pyqtSignal()

    def __init__(self, sound_manager, parent=None):
        super().__init__(parent)
        self.sound = sound_manager
        self.setIcon(self._make_icon())
        self.setToolTip("CopyNotify")

        self.menu = QMenu()

        # Заголовок
        title_action = QAction("CopyNotify", self.menu)
        title_action.setEnabled(False)
        font = title_action.font()
        font.setBold(True)
        title_action.setFont(font)
        self.menu.addAction(title_action)
        self.menu.addSeparator()

        # Автозапуск
        self.ast_action = QAction("Автозапуск з Windows", self.menu)
        self.ast_action.setCheckable(True)
        self.ast_action.setChecked(is_autostart_enabled())
        self.ast_action.triggered.connect(self._on_autostart)
        self.menu.addAction(self.ast_action)

        # Звук увімкнено/вимкнено
        self.sound_action = QAction("Звук при копіюванні", self.menu)
        self.sound_action.setCheckable(True)
        self.sound_action.setChecked(load_settings().get("sound", True))
        self.sound_action.triggered.connect(self._on_sound)
        self.menu.addAction(self.sound_action)

        # Тип звуку (підменю)
        self.sound_type_menu = QMenu("Тип звуку", self.menu)
        self.sound_type_actions = {}
        for code, name in SOUND_TYPES:
            act = QAction(name, self.sound_type_menu)
            act.setCheckable(True)
            act.setChecked(code == load_settings().get("sound_type", "click"))
            act.triggered.connect(lambda _, c=code: self._on_sound_type(c))
            self.sound_type_menu.addAction(act)
            self.sound_type_actions[code] = act
        self.menu.addMenu(self.sound_type_menu)

        # Гучність звуку (підменю)
        self.volume_menu = QMenu("Гучність звуку", self.menu)
        self.volume_actions = {}
        for v in [0, 25, 50, 75, 100]:
            act = QAction(f"{v}%", self.volume_menu)
            act.setCheckable(True)
            act.setChecked(v == load_settings().get("sound_volume", 70))
            act.triggered.connect(lambda _, val=v: self._on_sound_volume(val))
            self.volume_menu.addAction(act)
            self.volume_actions[v] = act
        self.menu.addMenu(self.volume_menu)

        self.menu.addSeparator()

        clear_action = QAction("Очистити буфер", self.menu)
        clear_action.triggered.connect(self.clear_buffer.emit)
        self.menu.addAction(clear_action)

        self.menu.addSeparator()

        quit_action = QAction("Вихід", self.menu)
        quit_action.triggered.connect(self.quit_app.emit)
        self.menu.addAction(quit_action)

        self.setContextMenu(self.menu)
        self.activated.connect(self._on_activated)

    def _make_icon(self):
        pixmap = QPixmap(32, 32)
        pixmap.fill(QColor(0, 0, 0, 0))
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QColor(0, 120, 215))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(4, 4, 24, 24, 6, 6)
        painter.setBrush(QColor(255, 119, 0))
        painter.drawEllipse(22, 2, 8, 8)
        painter.end()
        return QIcon(pixmap)

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.toggle_window.emit()

    def _on_autostart(self, checked):
        ok = set_autostart(checked)
        if not ok:
            self.ast_action.setChecked(not checked)
        else:
            self.toggle_autostart.emit(checked)

    def _on_sound(self, checked):
        self.toggle_sound.emit(checked)

    def _on_sound_type(self, code: str):
        # оновлюємо галочки
        for c, act in self.sound_type_actions.items():
            act.setChecked(c == code)
        self.sound_type_changed.emit(code)

    def _on_sound_volume(self, volume: int):
        for v, act in self.volume_actions.items():
            act.setChecked(v == volume)
        self.sound_volume_changed.emit(volume)
