# -*- coding: utf-8 -*-
from PyQt6.QtCore import (
    Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, pyqtProperty, QSize
)
from PyQt6.QtGui import QColor, QPainter, QLinearGradient, QBrush, QFont
from PyQt6.QtWidgets import (
    QApplication, QWidget, QHBoxLayout, QVBoxLayout, QLabel,
    QGraphicsOpacityEffect, QFrame
)

from windows_api import (
    set_ex_style, WS_EX_TRANSPARENT, WS_EX_NOACTIVATE, WS_EX_TOOLWINDOW,
    set_rounded_corners, set_acrylic_backdrop,
)
from content import detect


class ToastWindow(QWidget):
    """Компактне сповіщення у стилі Windows 11 Acrylic (за референсом)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.Tool |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)

        self.setFixedSize(340, 56)

        self.hwnd = int(self.winId())

        # НЕ забирає фокус, клік проходить крізь, не показується у панелі завдань
        set_ex_style(
            self.hwnd,
            WS_EX_TRANSPARENT | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW
        )

        # Заокруглені кути через DWM + Acrylic фон
        set_rounded_corners(self.hwnd, True)
        set_acrylic_backdrop(self.hwnd, 0x881C1E23)

        # ---------- Інтерфейс ----------
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(10)

        # Ліва неонова смужка (також прогрес-бар таймера)
        self.progress_bar = QFrame()
        self.progress_bar.setFixedSize(3, 36)
        self.progress_bar.setStyleSheet(
            "background: qlineargradient(x1:0, y1:0, x2:0, y2:1, "
            "stop:0 #00F0FF, stop:1 #FF7700); border-radius: 1px;"
        )
        layout.addWidget(self.progress_bar)

        # Текстовий контент
        content = QVBoxLayout()
        content.setContentsMargins(0, 0, 0, 0)
        content.setSpacing(2)

        self.header_label = QLabel()
        self.header_label.setStyleSheet(
            "color: #9FA3AF; font: 11px 'Segoe UI Variable Text';"
        )
        self.header_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

        self.body_label = QLabel()
        self.body_label.setStyleSheet(
            "color: #FFFFFF; font: 13px 'Segoe UI Variable Display'; "
            "font-weight: 500;"
        )
        self.body_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.body_label.setWordWrap(True)
        self.body_label.setFixedWidth(260)  # обмежуємо ширину тексту

        content.addWidget(self.header_label)
        content.addWidget(self.body_label)
        layout.addLayout(content)

        # Кнопка закриття ✕
        self.close_btn = QLabel("✕")
        self.close_btn.setStyleSheet(
            "color: rgba(255,255,255,0.4); font: 12px 'Segoe UI';"
        )
        self.close_btn.setFixedSize(20, 20)
        self.close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_btn.mousePressEvent = lambda e: self.close()
        layout.addWidget(self.close_btn)

        # ---------- Анімації ----------
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(0.0)

        self.fade_anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_anim.setDuration(180)
        self.fade_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        self.slide_anim = QPropertyAnimation(self, b"pos")
        self.slide_anim.setDuration(180)
        self.slide_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        self._scale = 1.0
        self.scale_anim = QPropertyAnimation(self, b"scale")
        self.scale_anim.setDuration(100)
        self.scale_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.scale_anim.finished.connect(self._scale_back)

        # ---------- Таймер ----------
        self.life_timer = QTimer()
        self.life_timer.setSingleShot(True)
        self.life_timer.timeout.connect(self.close)

        self.progress_timer = QTimer()
        self.progress_timer.timeout.connect(self._update_progress)

        self._progress_height = 36

        self._current_text = ""

    # ---------- Scale property (мікро- імпульс) ----------
    def get_scale(self):
        return self._scale

    def set_scale(self, value):
        self._scale = value
        w = int(340 * value)
        h = int(56 * value)
        self.setFixedSize(w, h)
        self._reposition()
        self.update()

    scale = pyqtProperty(float, get_scale, set_scale)

    def _scale_back(self):
        self.scale_anim.setStartValue(1.03)
        self.scale_anim.setEndValue(1.0)
        self.scale_anim.start()

    def _reposition(self):
        screen = QApplication.primaryScreen().geometry()
        x = screen.width() - self.width() - 16
        y = screen.height() - self.height() - 16
        self.move(x, y)

    # ---------- Показ ----------
    def show_content(self, text: str):
        self._current_text = text
        detected = detect(text)
        if not detected:
            return

        self.header_label.setText(detected["header"])
        self.body_label.setText(detected["body"])

        if detected["color"]:
            self.progress_bar.setStyleSheet(
                f"background: {detected['color']}; border-radius: 1px;"
            )
        else:
            self.progress_bar.setStyleSheet(
                "background: qlineargradient(x1:0, y1:0, x2:0, y2:1, "
                "stop:0 #00F0FF, stop:1 #FF7700); border-radius: 1px;"
            )

        self._reposition()

        # Анімація появи: виїзд справа + fade-in
        current = self.pos()
        self.slide_anim.setStartValue(QPoint(current.x() + 16, current.y()))
        self.slide_anim.setEndValue(current)
        self.slide_anim.start()

        self.opacity_effect.setOpacity(0.0)
        self.fade_anim.setStartValue(0.0)
        self.fade_anim.setEndValue(0.9)
        self.fade_anim.start()

        self.show()

        # Скидання таймера
        self._reset_timer()

        # Якщо вікно вже було відкрите (мульти-копіювання) — імпульс масштабу
        if self.isVisible():
            self.scale_anim.setStartValue(1.0)
            self.scale_anim.setEndValue(1.03)
            self.scale_anim.start()

    def _reset_timer(self):
        self.life_timer.stop()
        self.progress_timer.stop()
        self._progress_height = 36
        self.progress_bar.setFixedHeight(36)
        duration_ms = int(1500)  # 1.5 сек
        self.life_timer.start(duration_ms)
        self.progress_timer.start(30)

    def _update_progress(self):
        self._progress_height -= 36 * 30 / 1500
        if self._progress_height <= 0:
            self._progress_height = 0
            self.progress_timer.stop()
        self.progress_bar.setFixedHeight(max(1, int(self._progress_height)))

    def closeEvent(self, event):
        self.life_timer.stop()
        self.progress_timer.stop()
        super().closeEvent(event)
